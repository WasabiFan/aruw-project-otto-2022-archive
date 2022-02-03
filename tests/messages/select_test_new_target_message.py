import struct

from pytest import raises

from project_otto.messages import SelectNewTargetMessage

packet_format: str = "<I"


def test__parse__packs_and_unpacks_valid_data():
    # Given
    request_id: int = 123

    # When
    test_data: bytes = struct.pack(packet_format, request_id)
    result: SelectNewTargetMessage = SelectNewTargetMessage.parse(test_data)

    # Then
    assert result.request_id == request_id


def test__parse__raises_error_on_invalid_data():
    # Given
    request_id: int = 123
    expected_size = struct.calcsize(packet_format)

    # When
    test_data: bytes = struct.pack(packet_format, request_id)
    test_data += b"\x00"

    with raises(ValueError) as exception:
        _ = SelectNewTargetMessage.parse(test_data)

    # Then
    assert str(exception.value) == f"length of data must be {str(expected_size)}"
