from dataclasses import dataclass
from typing import Tuple

import pytest

from project_otto.beyblade_identification import PulseEstimator
from project_otto.time import Duration
from project_otto.timestamps import JetsonTimestamp
from tests._test_utils.interval_timestamp_generator import IntervalTimestampGenerator


def one_ms_interval_jetson_timestamp_generator() -> IntervalTimestampGenerator[JetsonTimestamp]:
    return IntervalTimestampGenerator(
        JetsonTimestamp(0), Duration(1_000), lambda x: JetsonTimestamp(x)
    )


def get_pulse_estimator() -> PulseEstimator[JetsonTimestamp]:
    return PulseEstimator(
        pulse_interval_prior=Duration.from_seconds(1.5),
        pulse_duration_prior=Duration.from_seconds(0.3),
        initial_time=JetsonTimestamp(0),
        interpolation_coefficient=0.5,
    )


def approx_equal(a: int, b: int, radius: int = 10) -> bool:
    return abs(a - b) < radius


@dataclass
class Pulsar:
    interval: Duration
    duration: Duration
    generator: IntervalTimestampGenerator[JetsonTimestamp]

    def next_pair(self) -> Tuple[bool, JetsonTimestamp]:
        timestamp = self.generator.next_timestamp()
        duration_radius = self.duration.duration_microsecs // 2
        position = (timestamp.time_microsecs + duration_radius) % self.interval.duration_microsecs
        pulse_indicator = position < self.duration.duration_microsecs
        return pulse_indicator, timestamp


@pytest.mark.parametrize(
    "interval_seconds, duration_seconds",
    [(1.0, 0.1), (2.0, 0.5), (4.0, 0.01), (1.1, 1.0), (5.0, 4.0)],
)
def test__update__estimates_correct_parameters(interval_seconds: float, duration_seconds: float):
    steps = 150_000

    pulsar = Pulsar(
        interval=Duration.from_seconds(interval_seconds),
        duration=Duration.from_seconds(duration_seconds),
        generator=one_ms_interval_jetson_timestamp_generator(),
    )

    estimator = get_pulse_estimator()

    for _ in range(steps):
        value, time_step = pulsar.next_pair()
        estimator.update(value, time_step)

    assert approx_equal(estimator.duration.duration_microsecs, pulsar.duration.duration_microsecs)
    assert approx_equal(estimator.interval.duration_microsecs, pulsar.interval.duration_microsecs)


@pytest.mark.parametrize(
    "initial, target, expected",
    [
        (JetsonTimestamp(100), JetsonTimestamp(1_100_000), JetsonTimestamp(1_650_100)),
        (JetsonTimestamp(1_000), JetsonTimestamp(2_500_000), JetsonTimestamp(3_151_000)),
        (JetsonTimestamp(1_800_000), JetsonTimestamp(2_500_000), JetsonTimestamp(3_450_000)),
        (JetsonTimestamp(1_800_000), JetsonTimestamp(1_200_000), JetsonTimestamp(1_950_000)),
    ],
)
def test__round_up__has_correct_value(
    initial: JetsonTimestamp, target: JetsonTimestamp, expected: JetsonTimestamp
):
    estimator = PulseEstimator(
        pulse_interval_prior=Duration.from_microseconds(1_500_000),
        pulse_duration_prior=Duration.from_microseconds(300_000),
        initial_time=initial,
        interpolation_coefficient=0.5,
    )

    actual = estimator.round_up(target)
    assert actual == expected


@pytest.mark.parametrize(
    "initial, target, expected",
    [
        (JetsonTimestamp(100), JetsonTimestamp(1_100_000), JetsonTimestamp(150_100)),
        (JetsonTimestamp(1_000), JetsonTimestamp(2_500_000), JetsonTimestamp(1_651_000)),
        (JetsonTimestamp(1_800_000), JetsonTimestamp(2_500_000), JetsonTimestamp(1_950_000)),
        (JetsonTimestamp(1_800_000), JetsonTimestamp(1_200_000), JetsonTimestamp(450_000)),
    ],
)
def test__round_down__has_correct_value(
    initial: JetsonTimestamp, target: JetsonTimestamp, expected: JetsonTimestamp
):
    estimator = PulseEstimator(
        pulse_interval_prior=Duration.from_microseconds(1_500_000),
        pulse_duration_prior=Duration.from_microseconds(300_000),
        initial_time=initial,
        interpolation_coefficient=0.5,
    )

    actual = estimator.round_down(target)
    assert actual == expected
