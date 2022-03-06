from pytest import approx

from project_otto.time import Duration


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
