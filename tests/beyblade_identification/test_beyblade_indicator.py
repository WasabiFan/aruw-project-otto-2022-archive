import random

import pytest

from project_otto.beyblade_identification import BeybladeIndicator
from project_otto.filters import LowPassFilter, float_interpolation_function
from tests._test_utils.fake_timestamp import one_second_interval_generator


@pytest.mark.parametrize(
    "seed, slow_interpolation_coefficient, fast_interpolation_coefficient",
    [(1, 0.1, 0.15), (3, 0.15, 0.25), (5, 0.05, 0.1)],
)
def test__update__yields_correct_values(
    seed: int, slow_interpolation_coefficient: float, fast_interpolation_coefficient: float
):
    # Given
    generator = one_second_interval_generator()
    steps = 1024
    rnd = random.Random(seed)
    values = [rnd.choice([True, False]) for _ in range(steps)]

    threshold = 0.5

    initial_time = generator.next_timestamp()
    slow = LowPassFilter(
        0.0, initial_time, slow_interpolation_coefficient, float_interpolation_function
    )
    fast = LowPassFilter(
        0.0, initial_time, fast_interpolation_coefficient, float_interpolation_function
    )

    indicator = BeybladeIndicator(
        threshold, initial_time, slow_interpolation_coefficient, fast_interpolation_coefficient
    )

    for value in values:
        # When
        current_time = generator.next_timestamp()
        slow.update(float(value), current_time)
        fast.update(float(value), current_time)
        indicator.update(value, current_time)

        # Then
        assert (slow.value >= threshold and fast.value >= threshold) == indicator.value


@pytest.mark.parametrize(
    "slow_interpolation_coefficient, fast_interpolation_coefficient",
    [(0.1, 0.15), (0.15, 0.25), (0.05, 0.1)],
)
def test__update__entry_slower_than_exit(
    slow_interpolation_coefficient: float, fast_interpolation_coefficient: float
):
    # Given
    assert slow_interpolation_coefficient < fast_interpolation_coefficient
    generator = one_second_interval_generator()
    steps = 1024
    threshold = 0.5

    indicator = BeybladeIndicator(
        threshold,
        generator.next_timestamp(),
        slow_interpolation_coefficient,
        fast_interpolation_coefficient,
    )

    # When (garbage)
    for _ in range(steps):
        indicator.update(False, generator.next_timestamp())

    entry_steps: int = 0
    while not indicator.value:
        entry_steps += 1
        indicator.update(True, generator.next_timestamp())

    for _ in range(steps):
        indicator.update(True, generator.next_timestamp())

    exit_steps: int = 0
    while indicator.value:
        exit_steps += 1
        indicator.update(False, generator.next_timestamp())

    # Then
    assert exit_steps < entry_steps
