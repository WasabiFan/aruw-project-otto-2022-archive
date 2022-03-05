from typing import Optional

from numpy.testing import assert_array_almost_equal

from project_otto.frames import WorldFrame
from project_otto.handlers import OdometryMessageHandler
from project_otto.messages import OdometryMessage
from project_otto.odometry import OdometryState
from project_otto.spatial import Position
from project_otto.time import TimestampedHistoryBuffer
from project_otto.timestamps import JetsonTimestamp, OdometryTimestamp

# TODO: https://gitlab.com/aruw/vision/project-otto/-/issues/205
ODOMETRY_MANUAL_TIME_OFFSET_USECS = 9_000


def test__create_state_and_load_into_buffer():
    # Given
    pos_x: float = 234.329
    pos_y: float = 13214.345
    pos_z: float = 538.2134
    t_pitch: float = 90  # degrees
    t_yaw: float = 90  # degrees
    time: int = 67345
    time_minus_fudge_factor = time - ODOMETRY_MANUAL_TIME_OFFSET_USECS
    odometry_message: OdometryMessage = OdometryMessage(pos_x, pos_y, pos_z, t_pitch, t_yaw, time)

    timestamp_value: int = 99999
    timestamp: JetsonTimestamp = JetsonTimestamp(timestamp_value)

    expected_orientation = (0.5, -0.5, 0.5, 0.5)

    odometry_buffer: TimestampedHistoryBuffer[
        JetsonTimestamp, OdometryState
    ] = TimestampedHistoryBuffer(1, 100000)

    handler: OdometryMessageHandler = OdometryMessageHandler(odometry_buffer)

    # When
    handler.handle(odometry_message, timestamp)
    result: Optional[OdometryState] = odometry_buffer.search(timestamp)

    # Then
    assert result is not None
    assert isinstance(result, OdometryState)

    assert_array_almost_equal(result.orientation.as_tuple(), expected_orientation)
    assert result.position == Position(pos_x, pos_y, pos_z, WorldFrame)
    assert result.timestamp == OdometryTimestamp(time_minus_fudge_factor)
