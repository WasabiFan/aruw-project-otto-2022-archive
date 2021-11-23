import struct

from pytest import approx, raises

from project_otto.frames import TurretFrame
from project_otto.messages import OdometryMessage
from project_otto.spatial import Position
from project_otto.timestamps import OdometryTimestamp


def pack_data(
    pos_x: float, pos_y: float, pos_z: float, t_pitch: float, t_yaw: float, time: int
) -> bytes:
    pos_x_bytes: bytes = bytearray(struct.pack("<f", pos_x))
    pos_y_bytes: bytes = bytearray(struct.pack("<f", pos_y))
    pos_z_bytes: bytes = bytearray(struct.pack("<f", pos_z))
    turret_pitch_bytes: bytes = bytearray(struct.pack("<f", t_pitch))
    turret_yaw_bytes: bytes = bytearray(struct.pack("<f", t_yaw))
    time_bytes: bytes = time.to_bytes(4, byteorder="little")

    return (
        pos_x_bytes + pos_y_bytes + pos_z_bytes + turret_pitch_bytes + turret_yaw_bytes + time_bytes
    )


def test__parse__packs_and_unpacks_valid_data():
    # Given
    pos_x: float = 234.329
    pos_y: float = 13214.345
    pos_z: float = 538.2134
    t_pitch: float = 123.6
    t_yaw: float = 297.1
    time: int = 67345

    # When
    test_data: bytes = pack_data(pos_x, pos_y, pos_z, t_pitch, t_yaw, time)

    result: OdometryMessage = OdometryMessage.parse(test_data)
    pos_res: Position[TurretFrame] = result.position
    pos_t_yaw: float = result.turret_yaw
    pos_t_pitch: float = result.turret_pitch
    pos_timestamp: OdometryTimestamp = result.timestamp

    # Then
    assert pos_res.x == approx(pos_x)
    assert pos_res.y == approx(pos_y)
    assert pos_res.z == approx(pos_z)
    assert pos_t_pitch == approx(t_pitch)
    assert pos_t_yaw == approx(t_yaw)
    assert pos_timestamp.time_microsecs == time


def test__parse__raises_error_on_invalid_data():
    # Given
    pos_x: float = 234.329
    pos_y: float = 13214.345
    pos_z: float = 538.2134
    t_pitch: float = 123.6
    t_yaw: float = 297.1
    time: int = 67345

    test_data: bytes = pack_data(pos_x, pos_y, pos_z, t_pitch, t_yaw, time) + bytes(b"\x00")

    # When
    expected_size: int = 24  # with packet format "<5fL"
    with raises(ValueError) as exception:
        _ = OdometryMessage.parse(test_data)

    # Then
    assert str(exception.value) == f"length of data must be {str(expected_size)}"


def test__parse__time_is_definitely_unsigned():
    # Given
    pos_x: float = 642.324
    pos_y: float = 73.235
    pos_z: float = 8725.758
    t_pitch: float = 23.6
    t_yaw: float = 180.1
    # timestamp greater than max of u16
    time: int = (2 ** 32) - 1

    # When
    test_data: bytes = pack_data(pos_x, pos_y, pos_z, t_pitch, t_yaw, time)

    result: OdometryMessage = OdometryMessage.parse(test_data)
    pos_res: Position[TurretFrame] = result.position
    pos_t_yaw: float = result.turret_yaw
    pos_t_pitch: float = result.turret_pitch
    pos_timestamp: OdometryTimestamp = result.timestamp

    # Then
    assert pos_res.x == approx(pos_x)
    assert pos_res.y == approx(pos_y)
    assert pos_res.z == approx(pos_z)
    assert pos_t_pitch == approx(t_pitch)
    assert pos_t_yaw == approx(t_yaw)
    assert pos_timestamp.time_microsecs == time
