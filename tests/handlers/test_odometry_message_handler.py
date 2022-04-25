from typing import List, Optional, Tuple

from numpy.testing import assert_array_almost_equal

from project_otto.frames import WorldFrame
from project_otto.handlers import OdometryMessageHandler
from project_otto.messages import OdometryMessage
from project_otto.odometry import OdometryState
from project_otto.spatial import Position
from project_otto.time import Duration, TimestampedHistoryBuffer
from project_otto.timestamps import JetsonTimestamp, OdometryTimestamp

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

    t1_time_minus_fudge_factor = t1_time - ODOMETRY_MANUAL_TIME_OFFSET_USECS

    timestamp_value: int = 99999
    timestamp: JetsonTimestamp = JetsonTimestamp(timestamp_value)

    expected_orientation = (0.5, -0.5, 0.5, 0.5)

    odometry_buffer: TimestampedHistoryBuffer[
        JetsonTimestamp, OdometryState
    ] = TimestampedHistoryBuffer(1, Duration.from_microseconds(100000))

    handler: OdometryMessageHandler = OdometryMessageHandler(odometry_buffer)

    # When
    handler.handle(odometry_message, timestamp)
    result: Optional[OdometryState] = odometry_buffer.search(timestamp)

    # Then
    assert result is not None
    assert isinstance(result, OdometryState)

    assert_array_almost_equal(result.orientation.as_tuple(), expected_orientation)
    assert result.position == Position[WorldFrame](pos_x, pos_y, pos_z)
    assert result.timestamp == OdometryTimestamp(t1_time_minus_fudge_factor)
