from typing import Any, Callable, Generic, TypeVar

from project_otto.time import Duration
from project_otto.timestamps import Timestamp

T = TypeVar("T", bound=Timestamp[Any])


class IntervalTimestampGenerator(Generic[T]):
    def __init__(self, start_time: T, interval: Duration, constructor: Callable[[int], T]):
        self._step = 0
        self._start_time = start_time
        self._interval = interval
        self._constructor = constructor

    def next_timestamp(self) -> T:
        result = self._constructor((self._start_time + self._step * self._interval).time_microsecs)
        self._step += 1
        return result
