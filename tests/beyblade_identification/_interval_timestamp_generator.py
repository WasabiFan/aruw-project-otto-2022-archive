from typing import Any, Generic, TypeVar, cast

from project_otto.time import Duration
from project_otto.timestamps import Timestamp

T = TypeVar("T", bound=Timestamp[Any])


class IntervalTimestampGenerator(Generic[T]):
    _start_time: T
    _interval: Duration
    _step: int

    def __init__(self, start_time: T, interval: Duration):
        self._step = 0
        self._start_time = start_time
        self._interval = interval

    def next_timestamp(self) -> T:
        result = cast(T, self._start_time + self._step * self._interval)
        self._step += 1
        return result
