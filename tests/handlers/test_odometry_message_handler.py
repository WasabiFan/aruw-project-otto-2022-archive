import abc
import logging
import math
import os
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pytest
from pytest import LogCaptureFixture

from project_otto._camera_config import TurretGeometryConfiguration
from project_otto.application_config import (
    ApplicationConfiguration,
    TargetConfiguration,
    TrackerConfiguration,
)
from project_otto.beyblade_identification import BeybladeIdentifier, BeybladeIdentifierConfiguration
from project_otto.config_deserialization import load_merged_yaml_from_files
from project_otto.frames import (
    ChassisOdometryReferencePointFrame,
    ChassisOrientedTurretBaseFrame,
    ColorCameraFrame,
    LauncherFrame,
    TurretBaseReferencePointFrame,
    TurretReferencePointFrame,
    TurretYawReferencePointFrame,
    WorldFrame,
)
from project_otto.geometry import Point
from project_otto.handlers import OdometryMessageHandler, OdometryTimestampMonotonicityError
from project_otto.image import Frameset, FrameSource
from project_otto.messages import OdometryMessage
from project_otto.odometry import ChassisOdometryState, TurretOdometryState
from project_otto.robot_clustering import RobotClusterer
from project_otto.spatial import MeasuredPosition, Orientation, Position, Transform
from project_otto.target_selection import TargetSelector, TurretAngleLimitsConfiguration
from project_otto.target_tracker import OpenCVKalmanTrackedTarget, TargetTracker, TrackedTarget
from project_otto.time import Duration, TimestampedHistoryBuffer
from project_otto.timestamps import JetsonTimestamp, OdometryTimestamp
from project_otto.turret import Turret, TurretId
from tests._test_utils import approx

# TODO: https://gitlab.com/aruw/vision/project-otto/-/issues/205
ODOMETRY_MANUAL_TIME_OFFSET_USECS = 9_000

IDENTITY_CONFIG = TurretGeometryConfiguration(
    Transform[ChassisOdometryReferencePointFrame, ChassisOrientedTurretBaseFrame].of_identity(),
    Position[TurretYawReferencePointFrame].of_origin(),
    Transform[TurretReferencePointFrame, ColorCameraFrame].of_identity(),
    Transform[ColorCameraFrame, ColorCameraFrame].of_identity(),
    Transform[TurretReferencePointFrame, LauncherFrame].of_identity(),
    TurretAngleLimitsConfiguration(0, 0, 0, 0),
)


@dataclass
class DummyFrameset(Frameset[ColorCameraFrame, JetsonTimestamp], metaclass=abc.ABCMeta):
    """Stuff"""

    def position_to_point(self, pos: Position[ColorCameraFrame]) -> Point[float]:
        """
        Projects a 3d position to a 2d point.
        """
        return Point(0, 0)

    def point_to_position(self, pt: Point[Any], depth: float) -> Position[ColorCameraFrame]:
        """
        Deprojects a 2d point with depth to a 3d position.
        """
        return Position[ColorCameraFrame](0, 0, 0)


class DummyFrameSource(FrameSource[ColorCameraFrame, JetsonTimestamp], metaclass=abc.ABCMeta):
    def wait_for_frames(self) -> DummyFrameset:
        """
        This method will block until a frameset is available, returning it.
        """
        return DummyFrameset(np.ndarray((0, 0)), np.ndarray((0, 0)), JetsonTimestamp(0), None)


class DummyTrackedTarget(TrackedTarget):
    """Dummy tracked target which simply accepts a new position and stores its age."""

    def __init__(
        self,
        config: TargetConfiguration,
        initial_measurement: MeasuredPosition[WorldFrame],
        initial_timestamp: JetsonTimestamp,
        instance_id: int,
    ):
        super().__init__(initial_timestamp, instance_id)
        self.position_history = [initial_measurement.position]
        self.time = initial_timestamp

    @property
    def latest_estimated_position(self) -> Position[WorldFrame]:
        return self.position_history[-1]

    def extrapolate_position(self, timestamp: JetsonTimestamp) -> Position[WorldFrame]:
        return self.position_history[-1]

    def update_from_new_position_measurement(
        self, measurement: MeasuredPosition[WorldFrame], timestamp: JetsonTimestamp
    ):
        self.position_history.append(measurement.position)
        self.time = timestamp

    def update_from_extrapolation(self, timestamp: JetsonTimestamp):
        self.time = timestamp

    def __eq__(self, other: Any):
        if self.position_history == other.position_history and self.time == other.time:
            return True
        return False


test_tracker_config = TrackerConfiguration(max_distance=8.0, max_staleness=Duration(32))
test_target_config = TargetConfiguration(
    num_independent_vars=3,
    num_derivatives=2,
    num_measured_vars=3,
    initial_derivative_variance=[1e13] * 6,
    ode_coefficients=np.array(
        [[[0, 0, 0], [0, 0, 0]], [[0, 0, 0], [0, 0, 0]], [[0, 0, 0], [0, 0, 0]]]
    ),
    intrinsic_noise=np.array([[0, 0, 0], [0, 0, 0], [1, 1, 1]]),
    measurement_map=np.array(
        [
            [[1, 0, 0], [0, 0, 0], [0, 0, 0]],
            [[0, 1, 0], [0, 0, 0], [0, 0, 0]],
            [[0, 0, 1], [0, 0, 0], [0, 0, 0]],
        ]
    ),
)
test_beyblade_id_config = BeybladeIdentifierConfiguration(
    max_radius=0.0,
    pulse_indicator_target_radius=0.0,
    pulse_interpolation_coefficient=0.0,
    pulse_duration_prior=Duration(0),
    pulse_interval_prior=Duration(0),
    relative_velocity_magnitude_threshold=0.0,
    enter_interpolation_coefficient=0.0,
    exit_interpolation_coefficient=0.0,
    indicator_threshold=0.0,
    indicator_z_rejection_threshold=0.0,
)


def test__create_state_and_load_into_buffer():
    # Given
    t1_time: int = 67345
    t1_pitch: float = 123.6
    t1_yaw: float = 297.1
    t2_time: int = 67344
    t2_pitch: float = 987.6
    t2_yaw: float = 543.2

    time: int = 67346
    pos_x: float = 234.329
    pos_y: float = 13214.345
    pos_z: float = 538.2134
    pitch: float = 69.42
    yaw: float = 69.42
    roll: float = 69.42

    turrets_list: List[Tuple[int, float, float]] = [
        (t1_time, t1_pitch, t1_yaw),
        (t2_time, t2_pitch, t2_yaw),
    ]

    odometry_message: OdometryMessage = OdometryMessage(
        time, pos_x, pos_y, pos_z, pitch, yaw, roll, turrets_list
    )

    timestamp_value: int = 99999
    timestamp: JetsonTimestamp = JetsonTimestamp(timestamp_value)

    chassis_buffer = TimestampedHistoryBuffer[JetsonTimestamp, ChassisOdometryState](
        1, Duration.from_microseconds(100000)
    )

    # Create a config, video dumper, and tracker
    base_config_path = os.path.join(os.path.dirname(__file__), "../../base_config.yaml")
    local_config_path = os.path.join(os.path.dirname(__file__), "../test_local_config.yaml")
    config = load_merged_yaml_from_files(
        [local_config_path, base_config_path], ApplicationConfiguration
    )
    tracker = TargetTracker(test_tracker_config, test_target_config, OpenCVKalmanTrackedTarget)
    clusterer = RobotClusterer[OpenCVKalmanTrackedTarget].from_config(config.robot_clusterer)
    selector = TargetSelector[OpenCVKalmanTrackedTarget](
        BeybladeIdentifier(test_beyblade_id_config), 0.0
    )

    turret_dataclass_list: Dict[TurretId, Turret] = {
        TurretId(0): Turret(
            config,
            TurretId(0),
            DummyFrameSource(),
            TimestampedHistoryBuffer(1, Duration(100000)),
            IDENTITY_CONFIG,
            None,
            tracker,
            clusterer,
            tracker,
            selector,
        ),
        TurretId(1): Turret(
            config,
            TurretId(1),
            DummyFrameSource(),
            TimestampedHistoryBuffer(1, Duration(100000)),
            IDENTITY_CONFIG,
            None,
            tracker,
            clusterer,
            tracker,
            selector,
        ),
    }
    handler: OdometryMessageHandler = OdometryMessageHandler(chassis_buffer, turret_dataclass_list)

    expected_chassis_orientation = (
        Orientation[WorldFrame]
        .from_euler_angles(math.radians(roll), math.radians(pitch), math.radians(yaw))
        .as_tuple()
    )
    expected_turret_1_pitch = (
        Orientation[WorldFrame].from_euler_angles(0, math.radians(t1_pitch), 0).as_tuple()
    )
    expected_turret_1_yaw = (
        Orientation[WorldFrame].from_euler_angles(0, 0, math.radians(t1_yaw)).as_tuple()
    )
    expected_turret_2_pitch = (
        Orientation[WorldFrame].from_euler_angles(0, math.radians(t2_pitch), 0).as_tuple()
    )
    expected_turret_2_yaw = (
        Orientation[WorldFrame].from_euler_angles(0, 0, math.radians(t2_yaw)).as_tuple()
    )

    # When
    handler.handle(odometry_message, timestamp + Duration(ODOMETRY_MANUAL_TIME_OFFSET_USECS))
    chassis_result: Optional[ChassisOdometryState] = chassis_buffer.search(timestamp)
    turret_1_result: Optional[TurretOdometryState] = turret_dataclass_list[
        TurretId(0)
    ].odometry_buffer.search(timestamp)
    turret_2_result: Optional[TurretOdometryState] = turret_dataclass_list[
        TurretId(1)
    ].odometry_buffer.search(timestamp)

    # Then
    assert chassis_result is not None
    assert turret_1_result is not None
    assert turret_2_result is not None
    assert isinstance(chassis_result, ChassisOdometryState)
    assert isinstance(turret_1_result, TurretOdometryState)
    assert isinstance(turret_2_result, TurretOdometryState)

    assert chassis_result.orientation.as_tuple() == approx(expected_chassis_orientation)
    assert turret_1_result.pitch.as_tuple() == approx(expected_turret_1_pitch)
    assert turret_2_result.pitch.as_tuple() == approx(expected_turret_2_pitch)

    assert turret_1_result.yaw.as_tuple() == approx(expected_turret_1_yaw)
    assert turret_2_result.yaw.as_tuple() == approx(expected_turret_2_yaw)

    assert chassis_result.position == Position[WorldFrame](pos_x, pos_y, pos_z)
    assert chassis_result.timestamp == OdometryTimestamp(time)
    assert turret_1_result.timestamp == OdometryTimestamp(t1_time)
    assert turret_2_result.timestamp == OdometryTimestamp(t2_time)


def test__buffer_entry_too_old(caplog: LogCaptureFixture):
    # Given
    turrets_state: List[Tuple[int, float, float]] = [(0, 0, 0)]
    odometry_message = OdometryMessage(0, 0, 0, 0, 0, 0, 0, turrets_state)

    odometry_buffer: TimestampedHistoryBuffer[
        JetsonTimestamp, TurretOdometryState
    ] = TimestampedHistoryBuffer(100, Duration.from_microseconds(1000))

    chassis_buffer: TimestampedHistoryBuffer[
        JetsonTimestamp, ChassisOdometryState
    ] = TimestampedHistoryBuffer(100, Duration.from_microseconds(1000))

    existing_timestamp = JetsonTimestamp(1000)
    chassis_buffer.add(
        existing_timestamp,
        ChassisOdometryState(
            Position[WorldFrame].of_origin(),
            Orientation[WorldFrame].of_identity(),
            OdometryTimestamp(0),
        ),
    )
    odometry_buffer.add(
        existing_timestamp,
        TurretOdometryState(
            Orientation[TurretYawReferencePointFrame].of_identity(),
            Orientation[TurretBaseReferencePointFrame].of_identity(),
            OdometryTimestamp(0),
        ),
    )

    # Create a config, video dumper, and tracker
    base_config_path = os.path.join(os.path.dirname(__file__), "../../base_config.yaml")
    local_config_path = os.path.join(os.path.dirname(__file__), "../test_local_config.yaml")
    config = load_merged_yaml_from_files(
        [local_config_path, base_config_path], ApplicationConfiguration
    )
    tracker = TargetTracker(test_tracker_config, test_target_config, OpenCVKalmanTrackedTarget)
    clusterer = RobotClusterer[OpenCVKalmanTrackedTarget].from_config(config.robot_clusterer)
    selector = TargetSelector[OpenCVKalmanTrackedTarget](
        BeybladeIdentifier(test_beyblade_id_config), 0.0
    )

    turret_dataclass_list: Dict[TurretId, Turret] = {
        TurretId(0): Turret(
            config,
            TurretId(0),
            DummyFrameSource(),
            odometry_buffer,
            IDENTITY_CONFIG,
            None,
            tracker,
            clusterer,
            tracker,
            selector,
        ),
    }

    new_timestamp_older_than_existing = JetsonTimestamp(998)

    handler = OdometryMessageHandler(chassis_buffer, turret_dataclass_list)

    # When
    handler.handle(
        odometry_message,
        new_timestamp_older_than_existing + Duration(ODOMETRY_MANUAL_TIME_OFFSET_USECS),
    )

    # Then
    assert caplog.record_tuples == [
        (
            "root",
            logging.WARNING,
            "Failed to register new chassis odometry data: Provided entry with timestamp 998 us is"
            + " not newer than existing latest timestamp 1000 us",
        ),
        (
            "root",
            logging.WARNING,
            "Failed to register new turret 0 odometry data: Provided entry with timestamp 998 us "
            + "is not newer than existing latest timestamp 1000 us",
        ),
    ]
    assert odometry_buffer.num_entries == 1


def test__non_monotone_messages_raises_error():
    # Given
    t1_time: int = 67345
    t1_pitch: float = 123.6
    t1_yaw: float = 297.1
    t2_time: int = 67344
    t2_pitch: float = 987.6
    t2_yaw: float = 543.2

    chassis_time_0: int = 67347
    chassis_time_1: int = 67346

    pos_x: float = 234.329
    pos_y: float = 13214.345
    pos_z: float = 538.2134
    pitch: float = 69.42
    yaw: float = 69.42
    roll: float = 69.42

    turrets_list: List[Tuple[int, float, float]] = [
        (t1_time, t1_pitch, t1_yaw),
        (t2_time, t2_pitch, t2_yaw),
    ]

    odometry_message_0 = OdometryMessage(
        chassis_time_0, pos_x, pos_y, pos_z, pitch, yaw, roll, turrets_list
    )

    odometry_message_1 = OdometryMessage(
        chassis_time_1, pos_x, pos_y, pos_z, pitch, yaw, roll, turrets_list
    )

    timestamp_0 = JetsonTimestamp(99999)
    timestamp_1 = JetsonTimestamp(100000)

    chassis_buffer = TimestampedHistoryBuffer[JetsonTimestamp, ChassisOdometryState](
        1, Duration.from_microseconds(100000)
    )

    # Create a config, video dumper, and tracker
    base_config_path = os.path.join(os.path.dirname(__file__), "../../base_config.yaml")
    local_config_path = os.path.join(os.path.dirname(__file__), "../test_local_config.yaml")
    config = load_merged_yaml_from_files(
        [local_config_path, base_config_path], ApplicationConfiguration
    )
    tracker = TargetTracker(test_tracker_config, test_target_config, OpenCVKalmanTrackedTarget)
    clusterer = RobotClusterer[OpenCVKalmanTrackedTarget].from_config(config.robot_clusterer)
    selector = TargetSelector[OpenCVKalmanTrackedTarget](
        BeybladeIdentifier(test_beyblade_id_config), 0.0
    )

    turret_dataclass_list: Dict[TurretId, Turret] = {
        TurretId(0): Turret(
            config,
            TurretId(0),
            DummyFrameSource(),
            TimestampedHistoryBuffer(1, Duration(100000)),
            IDENTITY_CONFIG,
            None,
            tracker,
            clusterer,
            tracker,
            selector,
        ),
        TurretId(1): Turret(
            config,
            TurretId(1),
            DummyFrameSource(),
            TimestampedHistoryBuffer(1, Duration(100000)),
            IDENTITY_CONFIG,
            None,
            tracker,
            clusterer,
            tracker,
            selector,
        ),
    }
    handler = OdometryMessageHandler(chassis_buffer, turret_dataclass_list)

    # When
    handler.handle(odometry_message_0, timestamp_0 + Duration(ODOMETRY_MANUAL_TIME_OFFSET_USECS))

    # Then
    expected_message = (
        f"Provided entry with timestamp {chassis_time_1} us is not greater than "
        + f"or equal to existing latest timestamp {chassis_time_0} us"
    )
    with pytest.raises(OdometryTimestampMonotonicityError, match=expected_message):
        handler.handle(
            odometry_message_1, timestamp_1 + Duration(ODOMETRY_MANUAL_TIME_OFFSET_USECS)
        )
