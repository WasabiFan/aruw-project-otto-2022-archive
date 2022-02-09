from collections import deque
from typing import Deque, Generic, Optional, TypeVar

from project_otto.spatial import Frame, Position, Vector

InFrame = TypeVar("InFrame", bound="Frame")


class PositionMovingAverage(Generic[InFrame]):
    """
    Represents a moving average of a point in 3d space over a sliding window specified length.

    The mean over the specified maximum window length is incrementally updated on every call to the
    update method. In the event that fewer than max_window_length positions have been provided,
    the mean corresponds the mean of all provided positions.

    Args:
        initial_estimate: the initial position estimate for the moving average.
        max_window_length: maximum length of the sliding window the moving average is computed over.
    """

    # mean(_buffer) == _mean is guaranteed as an invariant.
    _age: int
    _max_window_length: int
    _mean: Position[InFrame]
    _buffer: Deque[Position[InFrame]]

    def __init__(self, initial_estimate: Position[InFrame], max_window_length: int):
        self._age = 0
        self._max_window_length = max_window_length
        self._mean = initial_estimate
        self._buffer = deque([initial_estimate])

    @staticmethod
    def _position_as_vector(position: Position[InFrame]) -> Vector[InFrame]:
        return Vector.from_values(position.as_tuple())

    @property
    def age(self) -> int:
        """
        Returns the age of the moving average.

        Returns: number of updates which have been applied since the last time we received a new
        position estimate.
        """
        return self._age

    @property
    def max_window_length(self) -> int:
        """
        Returns: the maximum sliding window length over which the mean is computed.
        """
        return self._max_window_length

    @property
    def mean(self) -> Position[InFrame]:
        """
        Returns: the mean over the sliding window.
        """
        return self._mean

    def update(self, new_position: Optional[Position[InFrame]] = None):
        """
        Updates the moving average based on the new position estimate.

        If new_position is None, then the age of the moving average is incremented. Otherwise,
        the mean is incrementally updated such that it corresponds to the average of either the last
        max_window_length observed positions if the number of observed positions is greater than or
        equal to max_window_length or, otherwise, the average over all observed positions.

        Args:
            new_position: the newly observed position of the point or None if the point was not
                observed.
        """
        if new_position is None:
            self._age += 1
            return

        self._age = 0
        if len(self._buffer) == self._max_window_length:
            scale: float = 1 / len(self._buffer)

            old_position: Position[InFrame] = self._buffer.popleft()
            self._buffer.append(new_position)

            self._mean += scale * self._position_as_vector(new_position)
            self._mean -= scale * self._position_as_vector(old_position)
        else:
            new_scale: float = 1 / (1 + len(self._buffer))
            ratio: float = new_scale * len(self._buffer)

            scaled_mean: Vector[InFrame] = ratio * self._position_as_vector(self._mean)
            scaled_new_position: Vector[InFrame] = new_scale * self._position_as_vector(
                new_position
            )

            self._mean = Position.from_values((scaled_new_position + scaled_mean).as_tuple())

            self._buffer.append(new_position)
