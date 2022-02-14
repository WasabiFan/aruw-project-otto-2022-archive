import struct

from project_otto.frames import WorldFrame
from project_otto.messages import AutoAimTargetUpdateMessage
from project_otto.spatial import Position, Vector
from project_otto.timestamps import OdometryTimestamp


def test__serialize():
    # Given
    # Constants
    position_list = [1.1, 2, 3]
    velocity_list = [4, 5, 6]
    acceleration_list = [7, 8, 9]
    timestamp_int = 4294967295

    # Initialize objects using values from constants
    position = Position(position_list[0], position_list[1], position_list[2], WorldFrame)
    velocity = Vector(velocity_list[0], velocity_list[1], velocity_list[2], WorldFrame)
    acceleration = Vector(
        acceleration_list[0], acceleration_list[1], acceleration_list[2], WorldFrame
    )
    has_target = True
    mcb_timestamp = OdometryTimestamp(timestamp_int)

    # Create AutoAimTargetUpdateMessage object to test
    request = AutoAimTargetUpdateMessage(
        position, velocity, acceleration, has_target, mcb_timestamp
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
    assert bytes[37:42] == struct.pack("<I", timestamp_int)


def test__without_target__initializes_empty_message_with_no_target():
    # Given
    timestamp = OdometryTimestamp(5)

    # When
    message = AutoAimTargetUpdateMessage.without_target(timestamp)

    # Then
    assert message == AutoAimTargetUpdateMessage(
        Position(0, 0, 0, WorldFrame),
        Vector(0, 0, 0, WorldFrame),
        Vector(0, 0, 0, WorldFrame),
        False,
        timestamp,
    )


def test__with_target__initializes_populated_message_with_given_data():
    # Given
    timestamp = OdometryTimestamp(5)
    position = Position(1, 2, 3, WorldFrame)
    velocity = Vector(4, 5, 6, WorldFrame)
    acceleration = Vector(7, 8, 9, WorldFrame)

    # When
    message = AutoAimTargetUpdateMessage.with_target(position, velocity, acceleration, timestamp)

    # Then
    assert message == AutoAimTargetUpdateMessage(
        position,
        velocity,
        acceleration,
        True,
        timestamp,
    )
