import logging
from dataclasses import dataclass
from typing import Callable, List, Optional, Sequence, Set

from project_otto.application_config import ApplicationConfiguration, TurretGeometryConfiguration
from project_otto.data_logging import VideoDumper
from project_otto.frames import (
    ChassisOdometryReferencePointFrame,
    ColorCameraFrame,
    TurretBaseReferencePointFrame,
    TurretPitchReferencePointFrame,
    TurretYawReferencePointFrame,
    WorldFrame,
)
from project_otto.image import Frameset, FrameSource
from project_otto.odometry import ChassisOdometryState, TurretOdometryState
from project_otto.robomaster import RobotIdentity, TeamColor
from project_otto.robot_clustering import ObserverState, PlateOrbit, RobotClusterer
from project_otto.spatial import LinearUncertainty, MeasuredPosition, Position, Transform
from project_otto.target_detector import (
    CameraRelativeDetectedTargetSet,
    DetectedTargetPosition,
    DetectedTargetRegion,
    ImageDetectedTargetSet,
    WorldDetectedTargetSet,
    prune_invalid_targets,
)
from project_otto.target_selection import (
    BaseRejectionRule,
    IdentityRule,
    ScoredTarget,
    TargetSelector,
    TargetSelectorUpdateState,
    TurretAngleLimitsRule,
    TurretDistanceRule,
    TurretRotationDifferenceRule,
    select_target,
)
from project_otto.target_tracker import OpenCVKalmanTrackedTarget, TargetTracker
from project_otto.time import TimestampedHistoryBuffer
from project_otto.timestamps import JetsonTimestamp, OdometryTimestamp
from project_otto.transform_providers import TurretTransformProvider


def _positions_to_robot_targets(
    detection_confidence: float,
    team_color: TeamColor,
    uncertainty: LinearUncertainty[WorldFrame],
    positions: Sequence[Position[WorldFrame]],
) -> Set[DetectedTargetPosition[WorldFrame]]:
    """Helper function to force position set into a target tracker."""
    return set(
        DetectedTargetPosition(detection_confidence, team_color, MeasuredPosition(x, uncertainty))
        for x in positions
    )


@dataclass(frozen=True)
class TurretId:
    """
    ID for a specific turret.

    Args:
        id: The turret id, monotonically increasing from 0.
    """

    id: int

    def __str__(self) -> str:
        """
        Returns a string representation.

        Returns:
            The id in string form.
        """
        return str(self.id)


@dataclass
class TurretUpdateResult:
    """
    Wrapper class for temporary state that the turret outputs for use in the main loop.
    """

    transform_provider: TurretTransformProvider
    chassis_odometry: ChassisOdometryState
    rejected_detected_plates: Set[DetectedTargetRegion]
    filtered_plates: Set[DetectedTargetRegion]
    world_detected_target_set: WorldDetectedTargetSet


@dataclass
class Turret:
    """
    A single turret on the robot.

    Stores all the state associated with a single turret, such as a camera, odometry buffer, video
    dumper, and tracker. Can be updated with incoming sensor data.

    Args:
        config: The configuration file.
        turret_id: The turret ID.
        frameset_source: The camera used.
        odometry_buffer: The buffer for incoming odometry data.
        turret_identity: Transformation data for this specific turret.
        video_dumper: An optional video dumper for camera data.
        target_tracker: The target tracker used by this turret.
    """

    config: ApplicationConfiguration
    turret_id: TurretId

    frameset_source: FrameSource[ColorCameraFrame, JetsonTimestamp]
    odometry_buffer: TimestampedHistoryBuffer[JetsonTimestamp, TurretOdometryState]
    turret_identity: TurretGeometryConfiguration
    video_dumper: Optional[VideoDumper[Frameset[ColorCameraFrame, JetsonTimestamp]]]
    target_tracker: TargetTracker[OpenCVKalmanTrackedTarget]
    robot_clusterer: RobotClusterer[OpenCVKalmanTrackedTarget]
    robot_tracker: TargetTracker[OpenCVKalmanTrackedTarget]
    target_selector: TargetSelector[OpenCVKalmanTrackedTarget]

    def update(
        self,
        referee_robot_id: RobotIdentity,
        frameset: Frameset[ColorCameraFrame, JetsonTimestamp],
        detections: ImageDetectedTargetSet,
        chassis_buffer: TimestampedHistoryBuffer[JetsonTimestamp, ChassisOdometryState],
    ) -> Optional[TurretUpdateResult]:
        """
        Updates this turret state with a frame of data.

        Part of the "main loop" for Project Otto. Takes in information for a specific frame such as
        incoming camera data and detections, scans for relevant odometry data to produce a current
        set of transforms, and then builds a set of enemy plates in world frame. The target tracker
        for this turret is then updated with that information. Returns the created transform
        provider for use outside of this function.

        Args:
            referee_robot_id: The current robot identity during this update cycle.
            frameset: The camera image used this update cycle.
            detections: The set of detected plates used to update the tracker.
            chassis_buffer: The odometry buffer for chassis information.
        Returns:
            An TurretTransformProvider with transform data up to date with the given frameset.
        """
        # Filter out invalid plates
        filtered_plates = prune_invalid_targets(
            referee_robot_id.color, detections, self.config.plate_filtering
        )

        # Transform detections into 3D world-relative points
        camera_relative_detected_targets = CameraRelativeDetectedTargetSet.from_detected_rectangles(
            frameset,
            filtered_plates,
            self.config.plate_projection_uncertainty,
        )

        # Get chassis odometry corresponding to our frameset time, return early if one isn't found
        chassis_odometry = self._search_chassis_buffer(chassis_buffer, frameset.time)
        if not chassis_odometry:
            return None

        # Get turret odometry, return early if one isn't found
        turret_odometry = self._search_turret_buffer(frameset.time)
        if not turret_odometry:
            return None

        # Build a transform provider from the odometry
        transform_provider = self._build_transform_provider(turret_odometry, chassis_odometry)

        # Convert the camera relative targets to world relative with the transform provider
        world_relative_detected_target_set = WorldDetectedTargetSet.from_camera_relative(
            camera_relative_detected_targets,
            transform_provider,
            turret_odometry.timestamp,
        )

        # Update the target tracker
        self.target_tracker.update(world_relative_detected_target_set)

        # Cluster
        observer_state = ObserverState(chassis_odometry.position)
        self.robot_clusterer.update(
            observer_state, self.target_tracker.all_tracked_targets, frameset.time
        )

        # Return the transform provider we calculated for future use
        return TurretUpdateResult(
            transform_provider,
            chassis_odometry,
            detections.plates.difference(filtered_plates.plates),
            filtered_plates.plates,
            world_relative_detected_target_set,
        )

    def update_robots(
        self,
        observer_state: ObserverState[WorldFrame],
        merged_orbits_list: List[PlateOrbit[WorldFrame]],
        time: JetsonTimestamp,
    ):
        """
        Updates robot virtual plate tracker using positions provided by a global robot clusterer.

        Args:
            positions: deduced robot positions.
            time: the timestamp associated with the positions.
        """
        # TODO: Fix the data structures so that we don't need to build a dummy target set.
        clustered_detected_target_positions = _positions_to_robot_targets(
            detection_confidence=1.0,
            team_color=TeamColor.BLUE,
            uncertainty=LinearUncertainty[WorldFrame].from_variances(
                *[self.config.robot_uncertainty.robot_position_variance] * 3
            ),
            positions=[orbit.nearest(observer_state.position) for orbit in merged_orbits_list],
        )

        self.robot_tracker.update(
            WorldDetectedTargetSet(
                clustered_detected_target_positions,
                time,
                OdometryTimestamp(0),  # TODO: unused
            )
        )

    def update_selector(self, transform_provider: TurretTransformProvider):
        """
        Runs selection logic.
        """
        self.target_selector.update(
            TargetSelectorUpdateState(
                robot_selector=self._build_robot_selector(transform_provider),
                plate_selector=self._build_plate_selector(transform_provider),
                robots=self.robot_tracker.all_tracked_targets,
                plates=self.target_tracker.all_tracked_targets,
            )
        )

    # Searches a chassis buffer for a specific timestamp.
    def _search_chassis_buffer(
        self,
        chassis_buffer: TimestampedHistoryBuffer[JetsonTimestamp, ChassisOdometryState],
        timestamp: JetsonTimestamp,
    ) -> Optional[ChassisOdometryState]:
        chassis_odometry = chassis_buffer.search(timestamp)
        if chassis_odometry is None:
            oldest_in_buffer = chassis_buffer.oldest_timestamp
            latest_in_buffer = chassis_buffer.latest_timestamp
            logging.error(
                f"Frame timestamped at time {timestamp} "
                + "not within chassis odometry buffer range."
                + f" Buffer range is currently: [{oldest_in_buffer}, {latest_in_buffer}]"
            )
        return chassis_odometry

    # Searches the turret buffer for a specific timestamp.
    def _search_turret_buffer(self, timestamp: JetsonTimestamp) -> Optional[TurretOdometryState]:
        turret_odometry = self.odometry_buffer.search(timestamp)
        if turret_odometry is None:
            oldest_in_buffer = self.odometry_buffer.oldest_timestamp
            latest_in_buffer = self.odometry_buffer.latest_timestamp
            logging.error(
                f"Frame timestamped at time {timestamp} "
                + f"not within turret {self.turret_id}. odometry buffer range."
                + f" Buffer range is currently: [{oldest_in_buffer}, {latest_in_buffer}]"
            )
        return turret_odometry

    # Constructs a transform provider for this turret given current turret and chassis odometry.
    def _build_transform_provider(
        self, turret_odometry: TurretOdometryState, chassis_odometry: ChassisOdometryState
    ) -> TurretTransformProvider:
        turret_to_launcher_transform = self.turret_identity.turret_reference_to_launcher_transform
        # TODO: Benjamin says this should move:
        turret_to_camera_transform = (
            self.turret_identity.turret_reference_to_camera_transform.compose(
                self.turret_identity.turret_reference_to_camera_correction_transform
            )
        )

        world_to_chassis_reference_transform = Transform[
            WorldFrame, ChassisOdometryReferencePointFrame
        ](
            chassis_odometry.position,
            chassis_odometry.orientation,
        )

        chassis_to_turret_base_transform = (
            self.turret_identity.chassis_odometry_reference_to_turret_base_transform
        )

        turret_base_to_yaw_transform = Transform[
            TurretBaseReferencePointFrame, TurretYawReferencePointFrame
        ](Position[TurretBaseReferencePointFrame].of_origin(), turret_odometry.yaw)

        yaw_to_pitch_transform = Transform[
            TurretYawReferencePointFrame, TurretPitchReferencePointFrame
        ](
            self.turret_identity.yaw_reference_to_pitch_reference_translation,
            turret_odometry.pitch,
        )

        return TurretTransformProvider(
            world_to_chassis_reference_transform,
            chassis_to_turret_base_transform,
            turret_base_to_yaw_transform,
            yaw_to_pitch_transform,
            turret_to_launcher_transform,
            turret_to_camera_transform,
        )

    def _build_robot_selector(
        self,
        transform_provider: TurretTransformProvider,
    ) -> Callable[
        [Sequence[OpenCVKalmanTrackedTarget]], Optional[ScoredTarget[OpenCVKalmanTrackedTarget]]
    ]:

        # TODO: pull rules from config, https://gitlab.com/aruw/vision/project-otto/-/issues/163
        rules = [
            (TurretDistanceRule(10, transform_provider), 0.5),
            (TurretRotationDifferenceRule(transform_provider), 2),
            (
                TurretAngleLimitsRule(self.turret_identity.turret_angle_limits, transform_provider),
                1,
            ),
            (
                BaseRejectionRule(
                    self.turret_identity.chassis_odometry_reference_to_turret_base_transform,
                    self.config.sentry_base_rejector,
                ),
                1,
            ),
        ]

        return lambda targets: select_target(self.config.target_selector, rules, targets)

    def _build_plate_selector(
        self, transform_provider: TurretTransformProvider
    ) -> Callable[
        [Sequence[OpenCVKalmanTrackedTarget]], Optional[ScoredTarget[OpenCVKalmanTrackedTarget]]
    ]:

        # TODO: pull rules from config, https://gitlab.com/aruw/vision/project-otto/-/issues/163
        rules = [
            # TODO: different rules for sentry
            (TurretDistanceRule(10, transform_provider), 0.5),
            (IdentityRule(self.target_selector.plate_target), 0.25),
            (
                TurretAngleLimitsRule(self.turret_identity.turret_angle_limits, transform_provider),
                1,
            ),
            (
                BaseRejectionRule(
                    self.turret_identity.chassis_odometry_reference_to_turret_base_transform,
                    self.config.sentry_base_rejector,
                ),
                1,
            ),
        ]

        return lambda targets: select_target(self.config.target_selector, rules, targets)
