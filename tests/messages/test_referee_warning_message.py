from pytest import raises

from project_otto.messages import RefereeWarningMessage


def pack_data(warning_level: int, foul_robot_id: int) -> bytes:
    return warning_level.to_bytes(1, "little") + foul_robot_id.to_bytes(1, "little")


def test__parse__packs_and_unpacks_valid_data_max_values():
    # Given
    warning_level: int = 3
    foul_robot_id: int = 255

    # When
    test_data: bytes = pack_data(warning_level, foul_robot_id)

    result: RefereeWarningMessage = RefereeWarningMessage.parse(test_data)

    # Then
    assert result.warning_level == warning_level
    assert result.foul_robot_id == foul_robot_id


def test__parse__raises_error_on_invalid_data():
    # Given
    warning_level: int = 0
    foul_robot_id: int = 0

    test_data: bytes = (
        pack_data(
            warning_level,
            foul_robot_id,
        )
        + bytes(b"\x00")
    )

    # When
    expected_size: int = 2  # with packet format "<2B"
    with raises(ValueError) as exception:
        _ = RefereeWarningMessage.parse(test_data)

    # Then
    assert (
        str(exception.value)
        == f"length of data must be {str(expected_size)}, received {str(len(test_data))}"
    )
