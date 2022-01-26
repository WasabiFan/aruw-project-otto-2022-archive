# import struct

from pytest import raises

from project_otto.messages import RefereeCompetitionResultMessage


def pack_data(
    competition_result: int,
) -> bytes:
    return competition_result.to_bytes(1, "little")


def test__parse__packs_and_unpacks_valid_data_draw():
    # Given
    competition_result: int = 0

    # When
    test_data: bytes = pack_data(
        competition_result,
    )

    result: RefereeCompetitionResultMessage = RefereeCompetitionResultMessage.parse(test_data)

    # Then
    assert result.competition_result == competition_result


def test__parse__packs_and_unpacks_valid_data_red_team_victory():
    # Given
    competition_result: int = 1

    # When
    test_data: bytes = pack_data(
        competition_result,
    )

    result: RefereeCompetitionResultMessage = RefereeCompetitionResultMessage.parse(test_data)

    # Then
    assert result.competition_result == competition_result


def test__parse__packs_and_unpacks_valid_data_blue_team_victory():
    # Given
    competition_result: int = 2

    # When
    test_data: bytes = pack_data(
        competition_result,
    )

    result: RefereeCompetitionResultMessage = RefereeCompetitionResultMessage.parse(test_data)

    # Then
    assert result.competition_result == competition_result


def test__parse__raises_error_on_invalid_data():
    # Given
    competition_result: int = 0

    test_data: bytes = (
        pack_data(
            competition_result,
        )
        + bytes(b"\x00")
    )

    # When
    expected_size: int = 1  # with packet format "<B"
    with raises(ValueError) as exception:
        _ = RefereeCompetitionResultMessage.parse(test_data)

    # Then
    assert (
        str(exception.value)
        == f"length of data must be {str(expected_size)}, received {str(len(test_data))}"
    )
