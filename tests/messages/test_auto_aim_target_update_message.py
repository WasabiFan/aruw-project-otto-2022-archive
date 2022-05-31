import struct

from project_otto.frames import WorldFrame
from project_otto.messages import AutoAimTargetUpdateMessage, TargetUpdateTurretState
from project_otto.spatial import Position, Vector
from project_otto.target_selection import FireRate
from project_otto.time import Duration
from project_otto.timestamps import OdometryTimestamp


def test__serialize():
    # Given
    # Constants
    position_list = [1.1, 2, 3]
    velocity_list = [4, 5, 6]
    acceleration_list = [7, 8, 9]
    timestamp_int = 4294967295

    # Initialize objects using values from constants
    position = Position[WorldFrame](position_list[0], position_list[1], position_list[2])
    velocity = Vector[WorldFrame](velocity_list[0], velocity_list[1], velocity_list[2])
    acceleration = Vector[WorldFrame](
        acceleration_list[0], acceleration_list[1], acceleration_list[2]
    )
    has_target = True
    mcb_timestamp = OdometryTimestamp(timestamp_int)
    recommend_use_timed_shots = True
    target_hit_time_offset = Duration(1)
    target_pulse_interval = Duration(2)
    target_window_duration = Duration(4)

    # Create AutoAimTargetUpdateMessage object to test
    request = AutoAimTargetUpdateMessage(
        [
            TargetUpdateTurretState(
                position,
                velocity,
                acceleration,
                has_target,
                mcb_timestamp,
                FireRate.LOW,
                recommend_use_timed_shots,
                target_hit_time_offset,
                target_pulse_interval,
                target_window_duration,
            )
        ]
    )

    # When
    bytes = request.serialize()

    # Then
    float_size = 4
    start_of_position = 0
    start_of_velocity = 12
    start_of_acceleration = 24
    # When i=0:
    # Assert positionX, velocityX, and accelerationX
    # When i=1:
    # Assert positionY, velocityY, and accelerationY
    # When i=2:
    # Assert positionZ, velocityZ, and accelerationZ
    for i in range(2):
        assert bytes[
            start_of_position + i * float_size : start_of_position + (i + 1) * float_size
        ] == struct.pack("<f", position_list[i])
        assert bytes[
            start_of_velocity + i * float_size : start_of_velocity + (i + 1) * float_size
        ] == struct.pack("<f", velocity_list[i])
        assert bytes[
            start_of_acceleration + i * float_size : start_of_acceleration + (i + 1) * float_size
        ] == struct.pack("<f", acceleration_list[i])

    assert bytes[36:37] == struct.pack("<?", True)
    assert bytes[37:41] == struct.pack("<I", timestamp_int)
    assert bytes[41:42] == struct.pack("<B", FireRate.LOW.value)
    assert bytes[42:43] == struct.pack("<?", recommend_use_timed_shots)
    assert bytes[43:47] == struct.pack("<I", target_hit_time_offset.duration_microsecs)
    assert bytes[47:51] == struct.pack("<I", target_pulse_interval.duration_microsecs)
    assert bytes[51:55] == struct.pack("<I", target_window_duration.duration_microsecs)


def test__without_target__initializes_empty_message_with_no_target():
    # Given
    timestamp = OdometryTimestamp(5)

    # When
    message = TargetUpdateTurretState.without_target(timestamp)

    # Then
    assert message == TargetUpdateTurretState(
        Position[WorldFrame](0, 0, 0),
        Vector[WorldFrame](0, 0, 0),
        Vector[WorldFrame](0, 0, 0),
        False,
        timestamp,
        FireRate.ZERO,
        False,
        Duration(0),
        Duration(0),
        Duration(0),
    )


def test__with_target__initializes_populated_message_with_given_data():
    # Given
    timestamp = OdometryTimestamp(5)
    position = Position[WorldFrame](1, 2, 3)
    velocity = Vector[WorldFrame](4, 5, 6)
    acceleration = Vector[WorldFrame](7, 8, 9)

    # When
    message = TargetUpdateTurretState.with_target(
        position, velocity, acceleration, timestamp, FireRate.LOW
    )

    # Then
    assert message == TargetUpdateTurretState(
        position,
        velocity,
        acceleration,
        True,
        timestamp,
        FireRate.LOW,
        False,
        Duration(0),
        Duration(0),
        Duration(0),
    )


def test__with_timed_shots__initializes_populated_message_with_given_data():
    # Given
    timestamp = OdometryTimestamp(5)
    position = Position[WorldFrame](1, 2, 3)
    velocity = Vector[WorldFrame](4, 5, 6)
    acceleration = Vector[WorldFrame](7, 8, 9)

    target_hit_time_offset = Duration(1)
    target_pulse_interval = Duration(2)
    target_window_duration = Duration(4)

    # When
    message = TargetUpdateTurretState.with_timed_shots(
        position,
        velocity,
        acceleration,
        timestamp,
        target_hit_time_offset,
        target_pulse_interval,
        target_window_duration,
        FireRate.HIGH,
    )

    # Then
    assert message == TargetUpdateTurretState(
        position,
        velocity,
        acceleration,
        True,
        timestamp,
        FireRate.HIGH,
        True,
        target_hit_time_offset,
        target_pulse_interval,
        target_window_duration,
    )
