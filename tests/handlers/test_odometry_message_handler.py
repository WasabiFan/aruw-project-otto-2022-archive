import logging
import math
from typing import List, Optional, Tuple

from pytest import LogCaptureFixture

from project_otto.frames import (
    TurretBaseReferencePointFrame,
    WorldFrame,
    YawOdometryReferencePointFrame,
)
from project_otto.handlers import OdometryMessageHandler
from project_otto.messages import OdometryMessage
from project_otto.odometry import OdometryState
from project_otto.spatial import Orientation, Position
from project_otto.time import Duration, TimestampedHistoryBuffer
from project_otto.timestamps import JetsonTimestamp, OdometryTimestamp
from tests._test_utils import approx

# TODO: https://gitlab.com/aruw/vision/project-otto/-/issues/205
ODOMETRY_MANUAL_TIME_OFFSET_USECS = 9_000


def test__create_state_and_load_into_buffer():
    # Given
    t1_time: int = 67345
    t1_pitch: float = 90  # t1 pitch and yaw are important for the expected orientation assertion
    t1_yaw: float = 90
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

    odometry_buffer: TimestampedHistoryBuffer[
        JetsonTimestamp, OdometryState
    ] = TimestampedHistoryBuffer(1, Duration.from_microseconds(100000))

    handler: OdometryMessageHandler = OdometryMessageHandler(odometry_buffer)

    # When
    handler.handle(odometry_message, timestamp + Duration(ODOMETRY_MANUAL_TIME_OFFSET_USECS))
    result: Optional[OdometryState] = odometry_buffer.search(timestamp)

    # Then
    assert result is not None
    assert isinstance(result, OdometryState)

    assert result.pitch.as_tuple() == approx(
        Orientation.from_euler_angles(0, math.pi / 2, 0).as_tuple()
    )

    assert result.yaw.as_tuple() == approx(
        Orientation.from_euler_angles(0, 0, math.pi / 2).as_tuple()
    )

    assert result.position == Position[WorldFrame](pos_x, pos_y, pos_z)
    assert result.timestamp == OdometryTimestamp(t1_time)

    assert odometry_buffer.num_entries == 1


def test__buffer_entry_to_old(caplog: LogCaptureFixture):
    # Given
    turrets_state: List[Tuple[int, float, float]] = [(0, 0, 0)]
    odometry_message = OdometryMessage(0, 0, 0, 0, 0, 0, 0, turrets_state)
    odometry_buffer: TimestampedHistoryBuffer[
        JetsonTimestamp, OdometryState
    ] = TimestampedHistoryBuffer(100, Duration.from_microseconds(100000))

    existing_timestamp = JetsonTimestamp(1000)
    odometry_buffer.add(
        existing_timestamp,
        OdometryState(
            Position[WorldFrame].of_origin(),
            Orientation[YawOdometryReferencePointFrame].of_identity(),
            Orientation[TurretBaseReferencePointFrame].of_identity(),
            OdometryTimestamp(0),
        ),
    )

    new_timestamp_older_than_existing = JetsonTimestamp(998)

    handler = OdometryMessageHandler(odometry_buffer)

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
            "Failed to register new odometry data: Provided entry with timestamp 998 us is not"
            + " newer than existing latest timestamp 1000 us",
        )
    ]
    assert odometry_buffer.num_entries == 1
