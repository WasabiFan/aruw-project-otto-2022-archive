from pytest import raises

from project_otto.messages import RefereeRobotIDMessage


def pack_data(
    robot_id: int,
) -> bytes:
    return robot_id.to_bytes(1, "little")


def test__parse__packs_and_unpacks_valid_data_single_digit():
    # Given
    robot_id: int = 9

    # When
    test_data: bytes = pack_data(
        robot_id,
    )

    result: RefereeRobotIDMessage = RefereeRobotIDMessage.parse(test_data)

    # Then
    assert result.robot_id == robot_id


def test__parse__packs_and_unpacks_valid_data_triple_digit():
    # Given
    robot_id: int = 109

    # When
    test_data: bytes = pack_data(
        robot_id,
    )

    result: RefereeRobotIDMessage = RefereeRobotIDMessage.parse(test_data)

    # Then
    assert result.robot_id == robot_id


def test__parse__raises_error_on_invalid_data():
    # Given
    robot_id: int = 109

    test_data: bytes = (
        pack_data(
            robot_id,
        )
        + bytes(b"\x00")
    )

    # When
    expected_size: int = 1  # with packet format "<B"
    with raises(ValueError) as exception:
        _ = RefereeRobotIDMessage.parse(test_data)

    # Then
    assert (
        str(exception.value)
        == f"length of data must be {str(expected_size)}, received {str(len(test_data))}"
    )
