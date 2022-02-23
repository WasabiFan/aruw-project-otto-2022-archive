"""Target set in the world frame."""
from dataclasses import dataclass
from typing import Set, TypeVar

from project_otto.frames import WorldFrame, ColorCameraFrame
from project_otto.timestamps import JetsonTimestamp, OdometryTimestamp
from project_otto.transform_providers import CameraFrameToWorldFrameTransformProvider

from ._camera_relative_detected_target_set import CameraRelativeDetectedTargetSet
from ._target import DetectedTargetPosition
from ..spatial import Transform

InCameraFrame = TypeVar("InCameraFrame", bound=ColorCameraFrame)


@dataclass
class WorldDetectedTargetSet:
    """
    Target set of target regions in the world frame.
    """

    positions: Set[DetectedTargetPosition[WorldFrame]]
    jetson_timestamp: JetsonTimestamp
    odometry_timestamp: OdometryTimestamp

    @staticmethod
    def from_camera_relative(
        camera_relative_target_set: CameraRelativeDetectedTargetSet[InCameraFrame],
        to_world_transform: Transform[InCameraFrame, WorldFrame],
        odometry_timestamp: OdometryTimestamp,
    ) -> "WorldDetectedTargetSet":
        """
        Converts a set of targets detected in the frame relative to the camera to the world frame.

        Args:
            camera_relative_target_set: Set of detected target positions in the camera frame
            to_world_transform: Guaranteed provider of transform from camera frame to world
            odometry_timestamp: timestamp to which the given transform provider corresponds
        """
        jetson_timestamp = camera_relative_target_set.timestamp

        positions = set(
            (
                DetectedTargetPosition(
                    target.color,
                    to_world_transform.apply_to_position(target.position),
                )
                for target in camera_relative_target_set.positions
            )
        )

        return WorldDetectedTargetSet(positions, jetson_timestamp, odometry_timestamp)

    # TODO: Anti-overlap set union
    @staticmethod
    def union():
        pass
