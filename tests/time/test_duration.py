import math

import pytest

from project_otto.time import Duration
from tests._test_utils import approx


def test__eq__return_equal_unequal_correctly():
    # Given
    duration_0 = Duration(10)
    duration_1 = Duration(5)
    duration_2 = Duration(10)
    # Then
    assert duration_0 != duration_1 and duration_0 == duration_2


def test__add_sub__correct_durations_created():
    # Given
    duration_0 = Duration(10)
    duration_1 = Duration(5)
    # Then
    assert (
        duration_0 + duration_1 == duration_1 + duration_0 == Duration(15)
        and duration_0 - duration_1 == Duration(5)
        and duration_1 - duration_0 == Duration(-5)
    )


def test__mul_rmul_div__correct_durations_created():
    # Given
    duration_0 = Duration(10)
    scalar_value = 5.0
    # Then
    assert duration_0 * scalar_value == scalar_value * duration_0 == Duration(
        50
    ) and duration_0 / scalar_value == Duration(2)


def test__abs__correct_comparison():
    # Given
    duration_0 = Duration(10)
    duration_1 = Duration(-10)
    # Then
    assert duration_0 == abs(duration_1)


def test_comparison_operators_compare_correctly():
    # Given
    duration_0 = Duration(10)
    duration_1 = Duration(15)
    duration_2 = Duration(10)
    # Then
    assert (
        duration_0 < duration_1
        and duration_1 > duration_0
        and duration_0 <= duration_1
        and duration_1 >= duration_0
        and duration_0 <= duration_2
        and duration_0 >= duration_2
    )


def test__str__correct_representation():
    # Given
    duration_0 = Duration(10)
    duration_1 = Duration(-15)
    # Then
    assert str(duration_0) == "10 us" and str(duration_1) == "-15 us"


def test__duration_seconds__divides_by_one_million():
    # Given
    duration = Duration(1_000_000)

    # When
    seconds = duration.duration_seconds

    # Then
    assert seconds == approx(1)


def test__frequency__nonzero_duration_gives_correct_frequency():
    # Given
    duration = Duration(2000)

    # When
    frequency = duration.frequency_hz

    # Then
    assert frequency == approx(500)


def test__frequency__zero_duration_returns_infinite_frequency():
    # Given
    duration = Duration(0)

    # When
    frequency = duration.frequency_hz

    # Then
    assert frequency == math.inf


def test__from_seconds__seconds_converted_to_microseconds_correctly():
    # Given
    seconds = 0.5

    # When
    duration = Duration.from_seconds(seconds)

    # Then
    assert duration == Duration(500_000)


def test__parse_from_config_primitive__raises_exception_when_given_incorrect_type():
    # Given
    value = 55

    # When
    with pytest.raises(ValueError) as e:
        _ = Duration.parse_from_config_primitive(value)

    # Then
    assert str(e.value) == "Duration requires string time spec with units. Got: 55"


@pytest.mark.parametrize(
    ("input_str", "expected_error_message"),
    [
        ("", 'Malformed duration, must be number followed by unit suffix. Got: ""'),
        ("15 foo", "Unknown duration suffix \"foo\". Valid suffixes: ['us', 'ms', 's', 'm']"),
        ("ms", 'Malformed duration, must be number followed by unit suffix. Got: "ms"'),
        ("-1 ms", 'Malformed duration, must be number followed by unit suffix. Got: "-1 ms"'),
        ("_ ms", 'Malformed duration, must be number followed by unit suffix. Got: "_ ms"'),
        ("_12 ms", 'Malformed duration, must be number followed by unit suffix. Got: "_12 ms"'),
        ("12_ ms", 'Malformed duration, must be number followed by unit suffix. Got: "12_ ms"'),
        ("1.5 us", 'Microsecond time specs must be whole integers. Got: "1.5 us"'),
    ],
)
def test__parse_from_config_primitive__raises_exception_when_given_malformed_inputs(
    input_str: str, expected_error_message: int
):
    # When
    with pytest.raises(ValueError) as e:
        _ = Duration.parse_from_config_primitive(input_str)

    # Then
    assert str(e.value) == expected_error_message


@pytest.mark.parametrize(
    ("input_str", "expected_duration_us"),
    [
        ("0 us", 0),
        ("0 ms", 0),
        ("0 s", 0),
        ("0 m", 0),
        ("12345 us", 12345),
        ("12345us", 12345),
        ("12345 ms", 12_345_000),
        ("12345ms", 12_345_000),
        ("123 s", 123_000_000),
        ("123s", 123_000_000),
        ("1 m", 60_000_000),
        ("1m", 60_000_000),
    ],
)
def test__parse_from_config_primitive__basic_integers(input_str: str, expected_duration_us: int):
    # When
    result = Duration.parse_from_config_primitive(input_str)

    # Then
    assert result.duration_microsecs == expected_duration_us


@pytest.mark.parametrize(
    ("input_str", "expected_duration_us"),
    [
        ("1_234 us", 1234),
        ("1_2_3_4 us", 1234),
        ("1234   us", 1234),
        ("1_000.234 ms", 1_000_234),
    ],
)
def test__parse_from_config_primitive__special_formats(input_str: str, expected_duration_us: int):
    # When
    result = Duration.parse_from_config_primitive(input_str)

    # Then
    assert result.duration_microsecs == expected_duration_us


@pytest.mark.parametrize(
    ("input_str", "expected_duration_us"),
    [
        ("12345.6 ms", 12_345_600),
        ("1.2345 s", 1_234_500),
        ("0.5 m", 30_000_000),
        ("0.0001 ms", 0),
        ("0.001 ms", 1),
    ],
)
def test__parse_from_config_primitive__valid_decimals(input_str: str, expected_duration_us: int):
    # When
    result = Duration.parse_from_config_primitive(input_str)

    # Then
    assert result.duration_microsecs == expected_duration_us
