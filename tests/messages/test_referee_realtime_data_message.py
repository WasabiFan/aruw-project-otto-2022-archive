from pytest import raises

from project_otto.messages import RefereeRealtimeDataMessage


def pack_data(
    competition_type: int,
    competition_stage: int,
    remaining_round_time: int,
    update_unix_time: int,
    power_gimbal: bool,
    power_chassis: bool,
    power_shooter: bool,
) -> bytes:
    # Encode competition_type and competition stage as two 4-bit unsigned ints in same byte
    competition_type = competition_type & 0b00001111  # bitwise AND to ensure int is only 4-bits
    competition_stage = (
        competition_stage & 0b00001111
    ) << 4  # bitwise shift 4 to the left to prepare to OR the two ints together
    final_competition_int = (
        competition_type | competition_stage
    )  # combine two 4-bit ints into one 8-bit int
    competition_byte = bytes([final_competition_int])

    # Encode power_gimbal, power_chassis, and power_shooter into one byte
    power_gimbal_int = power_gimbal & 0b00000001
    power_chassis_int = (power_chassis & 0b00000001) << 1
    power_shooter_int = (power_shooter & 0b00000001) << 2
    final_power_int = power_gimbal_int | power_chassis_int | power_shooter_int
    power_byte = bytes([final_power_int])

    remaining_round_time_bytes: bytes = remaining_round_time.to_bytes(2, "little")
    update_unix_time_bytes: bytes = update_unix_time.to_bytes(8, "little")
    return competition_byte + remaining_round_time_bytes + update_unix_time_bytes + power_byte


def test__parse__packs_and_unpacks_valid_data_max_values():
    # Given
    competition_type: int = 5
    competition_stage: int = 5
    remaining_round_time: int = 65535
    update_unix_time: int = 18446744073709551615
    power_gimbal: bool = True
    power_chassis: bool = True
    power_shooter: bool = False

    # When
    test_data: bytes = pack_data(
        competition_type,
        competition_stage,
        remaining_round_time,
        update_unix_time,
        power_gimbal,
        power_chassis,
        power_shooter,
    )

    result: RefereeRealtimeDataMessage = RefereeRealtimeDataMessage.parse(test_data)

    # Then
    assert result.competition_type == competition_type
    assert result.competition_stage == competition_stage
    assert result.remaining_round_time == remaining_round_time
    assert result.update_unix_time == update_unix_time
    assert result.power_gimbal == power_gimbal
    assert result.power_chassis == power_chassis
    assert result.power_shooter == power_shooter


def test__parse__packs_and_unpacks_valid_data_mid_values():
    # Given
    competition_type: int = 2
    competition_stage: int = 3
    remaining_round_time: int = 652
    update_unix_time: int = 184467440737
    power_gimbal: bool = False
    power_chassis: bool = True
    power_shooter: bool = False

    # When
    test_data: bytes = pack_data(
        competition_type,
        competition_stage,
        remaining_round_time,
        update_unix_time,
        power_gimbal,
        power_chassis,
        power_shooter,
    )

    result: RefereeRealtimeDataMessage = RefereeRealtimeDataMessage.parse(test_data)

    # Then
    assert result.competition_type == competition_type
    assert result.competition_stage == competition_stage
    assert result.remaining_round_time == remaining_round_time
    assert result.update_unix_time == update_unix_time
    assert result.power_gimbal == power_gimbal
    assert result.power_chassis == power_chassis
    assert result.power_shooter == power_shooter


def test__parse__raises_error_on_invalid_data():
    # Given
    competition_type: int = 5
    competition_stage: int = 5
    remaining_round_time: int = 65535
    update_unix_time: int = 18446744073709551615
    power_gimbal: bool = False
    power_chassis: bool = True
    power_shooter: bool = False

    test_data: bytes = (
        pack_data(
            competition_type,
            competition_stage,
            remaining_round_time,
            update_unix_time,
            power_gimbal,
            power_chassis,
            power_shooter,
        )
        + bytes(b"\x00")
    )

    # When
    expected_size: int = 12  # with packet format "<cHQc"
    with raises(ValueError) as exception:
        _ = RefereeRealtimeDataMessage.parse(test_data)

    # Then
    assert (
        str(exception.value)
        == f"length of data must be {str(expected_size)}, received {str(len(test_data))}"
    )
