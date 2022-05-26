"""Pulse estimators are used to estimate the interval between plate transits."""
from typing import Any, Generic, Tuple, TypeVar

from project_otto.filters import LowPassFilter, float_interpolation_function
from project_otto.time import Duration
from project_otto.timestamps import Timestamp


def duration_interpolation_function(alpha: float, ts: Tuple[Duration, Duration]) -> Duration:
    """
    Linearly interpolates between the first duration of xs and the second duration of xs.

    alpha: the interpolation coefficient.
    xs: tuple, (x0, x1), of durations to interpolate between.

    Returns: (1 - alpha) * x0 + alpha * x_1
    """
    t0, t1 = ts
    xs = float(t0.duration_microsecs), float(t1.duration_microsecs)
    interpolated_time_microsecs: int = round(float_interpolation_function(alpha, xs))
    return Duration(interpolated_time_microsecs)


T = TypeVar("T", bound=Timestamp[Any])


class PulseEstimator(Generic[T]):
    """
    Represents the pulse estimator state.

    Pulse estimators estimate the interval between and duration of peaks for a provided pulsed
    signal. At each time step, a boolean and a timestamp are expected to be passed to the update
    method corresponding to the value of the pulsed signal at the specified timestamp.

    Args:
        pulse_interval_prior: the expected interval between pulses.
        pulse_duration_prior: the expected duration of pulses.
        initial_time: timestamp for the initial observation of a pulse.
        interpolation_coefficient: interpolation coefficient to use in updating the estimated
            pulse interval and pulse duration.
    """

    _latest_value: bool
    _latest_rising_edge: T
    _latest_falling_edge: T
    _interval_filter: LowPassFilter[Duration, T]
    _duration_filter: LowPassFilter[Duration, T]

    def __init__(
        self,
        pulse_interval_prior: Duration,
        pulse_duration_prior: Duration,
        initial_time: T,
        interpolation_coefficient: float,
    ):
        self._latest_value = False
        self._latest_rising_edge = initial_time
        self._latest_falling_edge = initial_time

        self._interval_filter = LowPassFilter[Duration, T](
            pulse_interval_prior,
            initial_time,
            interpolation_coefficient,
            duration_interpolation_function,
        )

        self._duration_filter = LowPassFilter[Duration, T](
            pulse_duration_prior,
            initial_time,
            interpolation_coefficient,
            duration_interpolation_function,
        )

    def update(self, value: bool, time_step: T):
        """
        Updates the estimator state based on the pulsed signal value for the current timestep.

        Args:
            value: the observed boolean value corresponding to the pulsed signal value the estimator
                is estimating.
            time_step: the time at which the boolean value was observed.
        """
        if not self._latest_value and value:
            self._interval_filter.update(time_step - self._latest_rising_edge, time_step)
            self._latest_rising_edge = time_step
        elif self._latest_value and not value:
            self._duration_filter.update(time_step - self._latest_rising_edge, time_step)
            self._interval_filter.update(time_step - self._latest_falling_edge, time_step)
            self._latest_falling_edge = time_step
        self._latest_value = value

    @property
    def interval(self) -> Duration:
        """
        Returns: the estimated interval between pulses.
        """
        return self._interval_filter.value

    @property
    def duration(self) -> Duration:
        """
        Returns: the estimated duration of pulses.
        """
        return self._duration_filter.value

    def round_down(self, target: T) -> T:
        """
        Rounds the target down to a timestamp which is estimated to reside at the center of a pulse.

        Args:
            target: the target timestamp to round down from.
        Returns: the center of the nearest pulse center to target less than target.
        """
        interval_microsecs = self._interval_filter.value.duration_microsecs
        latest_time = self._latest_rising_edge + (self._duration_filter.value / 2)
        ticks = (target - latest_time).duration_microsecs // interval_microsecs
        return latest_time + Duration(ticks * interval_microsecs)

    def round_up(self, target: T) -> T:
        """
        Rounds the target up to a timestamp which is estimated to reside at the center of a pulse.

        Args:
            target: the target timestamp to round up from.
        Returns: the center of the nearest pulse center to target greater than target.
        """
        return self.round_down(target) + self._interval_filter.value
