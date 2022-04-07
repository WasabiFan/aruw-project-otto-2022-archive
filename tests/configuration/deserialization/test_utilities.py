import pytest

from project_otto.configuration.deserialization.utilities import assert_is_list


def test__assert_is_list__empty_list_passes_check():
    # Given
    value = []

    # When
    result = assert_is_list(value, float)

    # Then
    assert result == []


def test__assert_is_list__dictionary_input_raises_error():
    # Given
    value = {}

    # When
    with pytest.raises(ValueError) as exception:
        _ = assert_is_list(value, float)

    # Then
    assert str(exception.value) == "Expected list, got {}"


def test__assert_is_list__element_without_list_input_raises_error():
    # Given
    value = 5.5

    # When
    with pytest.raises(ValueError) as exception:
        _ = assert_is_list(value, float)

    # Then
    assert str(exception.value) == "Expected list, got 5.5"


def test__assert_is_list__correct_list_of_floats_passes_check():
    # Given
    value = [1.2, 5.5, 99.2]

    # When
    result = assert_is_list(value, float)

    # Then
    assert result == [1.2, 5.5, 99.2]


def test__assert_is_list__correct_list_of_strings_passes_check():
    # Given
    value = ["abc", "fff", "123"]

    # When
    result = assert_is_list(value, str)

    # Then
    assert result == ["abc", "fff", "123"]


def test__assert_is_list__unanimous_incorrect_types_raises_error():
    # Given
    value = [4, 99, -12]

    # When
    with pytest.raises(ValueError) as exception:
        _ = assert_is_list(value, float)

    # Then
    assert (
        str(exception.value)
        == "All list elements must be of type <class 'float'>, got [4, 99, -12]"
    )


def test__assert_is_list__single_incorrect_type_raises_error():
    # Given
    value = ["foo", 12, "bar"]

    # When
    with pytest.raises(ValueError) as exception:
        _ = assert_is_list(value, float)

    # Then
    assert (
        str(exception.value)
        == "All list elements must be of type <class 'float'>, got ['foo', 12, 'bar']"
    )
