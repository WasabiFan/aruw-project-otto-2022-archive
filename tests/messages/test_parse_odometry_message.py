import struct
from typing import List, Tuple

from pytest import raises

from project_otto.messages import OdometryMessage
from tests._test_utils import approx


def pack_data(
    time: int,
    pos_x: float,
    pos_y: float,
    pos_z: float,
    pitch: float,
    yaw: float,
    roll: float,
    num_turrets: int,
    turrets_list: List[Tuple[int, float, float]],
) -> bytes:
    time_bytes: bytes = time.to_bytes(4, byteorder="little")

    pos_x_bytes: bytes = bytearray(struct.pack("<f", pos_x))
    pos_y_bytes: bytes = bytearray(struct.pack("<f", pos_y))
    pos_z_bytes: bytes = bytearray(struct.pack("<f", pos_z))
    pitch_bytes: bytes = bytearray(struct.pack("<f", pitch))
    yaw_bytes: bytes = bytearray(struct.pack("<f", yaw))
    roll_bytes: bytes = bytearray(struct.pack("<f", roll))

    num_turrets_bytes: bytes = bytearray(struct.pack("<B", num_turrets))

    turrets_bytes: bytes = bytearray()
    for turret_tuple in turrets_list:
        turrets_bytes += struct.pack("<L", turret_tuple[0])
        turrets_bytes += struct.pack("<f", turret_tuple[1])
        turrets_bytes += struct.pack("<f", turret_tuple[2])

    return (
        time_bytes
        + pos_x_bytes
        + pos_y_bytes
        + pos_z_bytes
        + pitch_bytes
        + yaw_bytes
        + roll_bytes
        + num_turrets_bytes
        + turrets_bytes
    )


def test__parse__packs_and_unpacks_valid_data():
    # Given
    time: int = 67345
    pos_x: float = 234.329
    pos_y: float = 13214.345
    pos_z: float = 538.2134
    pitch: float = 69.42
    yaw: float = 69.42
    roll: float = 69.42
    num_turrets: int = 2
    t1_time: int = 67346
    t1_pitch: float = 123.6
    t1_yaw: float = 297.1
    t2_time: int = 67345
    t2_pitch: float = 987.6
    t2_yaw: float = 543.2

    t1_tuple: Tuple[int, float, float] = (t1_time, t1_pitch, t1_yaw)
    t2_tuple: Tuple[int, float, float] = (t2_time, t2_pitch, t2_yaw)
    turrets_list: List[Tuple[int, float, float]] = [t1_tuple, t2_tuple]

    # When
    test_data: bytes = pack_data(
        time, pos_x, pos_y, pos_z, pitch, yaw, roll, num_turrets, turrets_list
    )

    result: OdometryMessage = OdometryMessage.parse(test_data)
    result_time: int = result.time
    result_x_pos: float = result.x_pos
    result_y_pos: float = result.y_pos
    result_z_pos: float = result.z_pos
    result_turrets: List[Tuple[int, float, float]] = result.turrets

    # Then
    assert result_time == time
    assert result_x_pos == approx(pos_x)
    assert result_y_pos == approx(pos_y)
    assert result_z_pos == approx(pos_z)
    assert result.pitch == approx(pitch)
    assert result.yaw == approx(yaw)
    assert result.roll == approx(roll)
    assert len(result_turrets) == num_turrets
    assert result_turrets[0][0] == t1_time
    assert result_turrets[0][1] == approx(t1_pitch)
    assert result_turrets[0][2] == approx(t1_yaw)
    assert result_turrets[1][0] == t2_time
    assert result_turrets[1][1] == approx(t2_pitch)
    assert result_turrets[1][2] == approx(t2_yaw)


def test__parse__raises_error_on_invalid_data():
    # Given
    time: int = 67345
    pos_x: float = 234.329
    pos_y: float = 13214.345
    pos_z: float = 538.2134
    pitch: float = 69.42
    yaw: float = 69.42
    roll: float = 69.42
    num_turrets: int = 2
    t1_time: int = 67346
    t1_pitch: float = 123.6
    t1_yaw: float = 297.1
    t2_time: int = 67345
    t2_pitch: float = 987.6
    t2_yaw: float = 543.2

    t1_tuple: Tuple[int, float, float] = (t1_time, t1_pitch, t1_yaw)
    t2_tuple: Tuple[int, float, float] = (t2_time, t2_pitch, t2_yaw)
    turrets_list: List[Tuple[int, float, float]] = [t1_tuple, t2_tuple]

    test_data: bytes = pack_data(
        time, pos_x, pos_y, pos_z, pitch, yaw, roll, num_turrets, turrets_list
    ) + bytes(b"\x00")

    # When
    expected_size: int = 29 + 12 * 2  # with packet format "<L3fB" + L2f * 2 turrets
    with raises(ValueError) as exception:
        _ = OdometryMessage.parse(test_data)

    # Then
    assert (
        str(exception.value)
        == f"length of data must be {str(expected_size)}, received {str(len(test_data))}"
    )


def test__parse__raises_error_on_extra_turrets():
    # Given
    time: int = 67345
    pos_x: float = 234.329
    pos_y: float = 13214.345
    pos_z: float = 538.2134
    pitch: float = 69.42
    yaw: float = 69.42
    roll: float = 69.42
    num_turrets: int = 3  # Intentionally incorrect, we are providing 2 turret pitch/yaw pairs
    t1_time: int = 67346
    t1_pitch: float = 123.6
    t1_yaw: float = 297.1
    t2_time: int = 67345
    t2_pitch: float = 987.6
    t2_yaw: float = 543.2

    t1_tuple: Tuple[int, float, float] = (t1_time, t1_pitch, t1_yaw)
    t2_tuple: Tuple[int, float, float] = (t2_time, t2_pitch, t2_yaw)
    turrets_list: List[Tuple[int, float, float]] = [t1_tuple, t2_tuple]
    test_data: bytes = pack_data(
        time, pos_x, pos_y, pos_z, pitch, yaw, roll, num_turrets, turrets_list
    )

    # When
    with raises(ValueError) as exception:
        _ = OdometryMessage.parse(test_data)

    # Then
    assert (
        str(exception.value)
        == f"expected {str(num_turrets)} turrets, received {str(len(turrets_list))}"
    )


def test__parse__time_is_definitely_unsigned():
    # Given
    time: int = (2 ** 32) - 1  # timestamp greater than max of u16
    pos_x: float = 234.329
    pos_y: float = 13214.345
    pos_z: float = 538.2134
    pitch: float = 69.42
    yaw: float = 69.42
    roll: float = 69.42
    num_turrets: int = 2
    t1_time: int = (2 ** 32) - 1  # timestamp greater than max of u16
    t1_pitch: float = 123.6
    t1_yaw: float = 297.1
    t2_time: int = (2 ** 32) - 1  # timestamp greater than max of u16
    t2_pitch: float = 987.6
    t2_yaw: float = 543.2

    t1_tuple: Tuple[int, float, float] = (t1_time, t1_pitch, t1_yaw)
    t2_tuple: Tuple[int, float, float] = (t2_time, t2_pitch, t2_yaw)
    turrets_list: List[Tuple[int, float, float]] = [t1_tuple, t2_tuple]

    # When
    test_data: bytes = pack_data(
        time, pos_x, pos_y, pos_z, pitch, yaw, roll, num_turrets, turrets_list
    )

    result: OdometryMessage = OdometryMessage.parse(test_data)
    result_time: int = result.time
    result_x_pos: float = result.x_pos
    result_y_pos: float = result.y_pos
    result_z_pos: float = result.z_pos
    result_turrets: List[Tuple[int, float, float]] = result.turrets

    # Then
    assert result_time == time
    assert result_x_pos == approx(pos_x)
    assert result_y_pos == approx(pos_y)
    assert result_z_pos == approx(pos_z)
    assert result.pitch == approx(pitch)
    assert result.yaw == approx(yaw)
    assert result.roll == approx(roll)
    assert len(result_turrets) == num_turrets
    assert result_turrets[0][0] == t1_time
    assert result_turrets[0][1] == approx(t1_pitch)
    assert result_turrets[0][2] == approx(t1_yaw)
    assert result_turrets[1][0] == t2_time
    assert result_turrets[1][1] == approx(t2_pitch)
    assert result_turrets[1][2] == approx(t2_yaw)
