from numpy.testing import assert_array_almost_equal

from project_otto.filters import LowPassFilter, float_interpolation_function
from tests._test_utils.fake_timestamp import one_second_interval_generator


def test__update__value_equals_initial_value_on_init():
    # Given
    generator = one_second_interval_generator()
    filter = LowPassFilter(0.0, generator.next_timestamp(), 0.5, float_interpolation_function)
    # Then
    assert filter.value == 0.0


def test__update__value_equals_initial_value_after_update_with_no_elapsed_time():
    # Given
    initial_time = one_second_interval_generator().next_timestamp()
    filter = LowPassFilter(0.0, initial_time, 0.5, float_interpolation_function)

    # When
    filter.update(1.0, initial_time)

    # Then
    assert filter.value == 0.0


def test__update__one_update_step_correct_value_0():
    # Given
    generator = one_second_interval_generator()
    filter = LowPassFilter(0.0, generator.next_timestamp(), 0.5, float_interpolation_function)

    # When
    filter.update(1.0, generator.next_timestamp())

    # Then
    assert filter.value == 0.5


def test__update__one_update_step_correct_value_1():
    # Given
    generator = one_second_interval_generator()
    filter = LowPassFilter(-1.0, generator.next_timestamp(), 0.5, float_interpolation_function)

    # When
    filter.update(1.0, generator.next_timestamp())

    # Then
    assert filter.value == 0.0


def test__update__one_update_step_correct_value_2():
    # Given
    generator = one_second_interval_generator()
    filter = LowPassFilter(0.0, generator.next_timestamp(), 0.25, float_interpolation_function)

    # When
    filter.update(2.0, generator.next_timestamp())

    # Then
    assert filter.value == 0.5


def test__update__two_update_step_correct_value_0():
    # Given
    generator = one_second_interval_generator()
    filter = LowPassFilter(0.0, generator.next_timestamp(), 0.5, float_interpolation_function)

    # When
    filter.update(1.0, generator.next_timestamp())
    filter.update(1.0, generator.next_timestamp())

    # Then
    assert filter.value == 0.75


def test__update__two_update_step_correct_value_1():
    # Given
    generator = one_second_interval_generator()
    filter = LowPassFilter(-1.0, generator.next_timestamp(), 0.5, float_interpolation_function)

    # When
    filter.update(1.0, generator.next_timestamp())
    filter.update(1.0, generator.next_timestamp())

    # Then
    assert filter.value == 0.5


def test__update__two_update_step_correct_value_2():
    # Given
    generator = one_second_interval_generator()
    filter = LowPassFilter(0.0, generator.next_timestamp(), 0.25, float_interpolation_function)

    # When
    filter.update(2.0, generator.next_timestamp())
    filter.update(2.0, generator.next_timestamp())

    # Then
    assert filter.value == 0.875


def test__update___converges_to_correct_value_0():
    # Given
    generator = one_second_interval_generator()
    steps = 1024
    filter = LowPassFilter(0.0, generator.next_timestamp(), 0.25, float_interpolation_function)

    # When
    for _ in range(steps):
        filter.update(2.0, generator.next_timestamp())

    # Then
    assert_array_almost_equal(2.0, filter.value)


def test__update___converges_to_correct_value_1():
    # Given
    generator = one_second_interval_generator()
    steps = 1024
    filter = LowPassFilter(0.0, generator.next_timestamp(), 0.25, float_interpolation_function)

    # When
    for _ in range(steps):
        filter.update(-2.0, generator.next_timestamp())

    # Then
    assert_array_almost_equal(-2.0, filter.value)
