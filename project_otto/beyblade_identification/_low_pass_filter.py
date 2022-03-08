import math
from typing import Any, Generic, TypeVar

from project_otto.timestamps import Timestamp

T = TypeVar("T", bound=Timestamp[Any])


class LowPassFilter(Generic[T]):
    """
    Represents the low pass filter state.

    Args:
        initial_value: the initial value for the low pass filter.
        initial_time: timestamp for the observation of initial_value.
        interpolation_coefficient: the interpolation coefficient, alpha, to use in the standard low
            pass filter update rule given one second has elapsed between the last observation and
            the current observation.
    """

    _lambda: float
    _value: float
    _latest_update_time_stamp: T

    def __init__(self, initial_value: float, initial_time: T, interpolation_coefficient: float):
        if not 0.0 < interpolation_coefficient < 1.0:
            raise ValueError(
                f"Expected 0.0 < interpolation_coefficient < 1.0, got {interpolation_coefficient}"
            )
        self._lambda = -math.log(1.0 - interpolation_coefficient)
        self._value = initial_value
        self._latest_update_time_stamp = initial_time

    def update(self, value: float, current_time: T):
        """
        Updates the low pass filter state based on the new observed value and the current time.

        Args:
            value: the observed value for the provided time_step.
        """
        elapsed = max(0.0, (current_time - self._latest_update_time_stamp).duration_seconds)
        alpha = 1.0 - math.exp(-self._lambda * elapsed)
        self._value = alpha * value + (1.0 - alpha) * self._value
        self._latest_update_time_stamp = current_time

    @property
    def value(self) -> float:
        """
        Returns: the current low pass filter value estimate.
        """
        return self._value
