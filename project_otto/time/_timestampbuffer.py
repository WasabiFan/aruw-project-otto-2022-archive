import bisect
from threading import Lock
from typing import Any, Callable, Collection, Generic, Iterator, Optional, OrderedDict, TypeVar

from ._duration import Duration
from ._timestamp import Timestamp

Key = TypeVar("Key", bound="Timestamp[Any]")
Value = TypeVar("Value")

"""
Intended changes
change all public methods to do `with lock: blah blah blah`
implement a custom iterator, must be used with `with` format to properly acquire lock
A implements IterableInterface:
inits with data and lock
__enter__: lock acquire
__exit__: lock release
__next__: normal format (needs to check if lock has been acquired, probably with boolean)

buffer gets a .locked_iterator() method


"""

class LockedIterator(Iterator[Key]):
    def __init__(self, keys : Collection[Key], lock : Lock):
        self.keys = iter(keys)
        self.lock = lock
        self.lock_acquired = False
    def __enter__(self):
        _ = self.lock.acquire()
        self.lock_acquired = True
    def __exit__(self):
        self.lock.release()
        self.lock_acquired = False
    def __next__(self) -> Key:
        if self.lock_acquired:
            return next(self.keys)
        raise RuntimeError(f"{str(self.lock)} is not held by iterator when calling next")


class TimestampedHistoryBuffer(Generic[Key, Value]):
    """
    A map-like buffer that allows users to look up entries via their approximate timestamp.

    Entries can be any data type. Searching in the buffer for a timestamp returns the
    timestamp-entry pair closest to the timestamp. Does not support adding timestamps that are
    older than existing.

    Args:
        _capacity: maximum number of timestamp-entry pairs stored. Must be greater than 0.
        _maximum_entry_age:
            maximum time in microseconds that timestamp-entry pairs are stored. Updated whenever
            new timestamp-entry pair is added. Must be greater than 0.
    """

    def __init__(self, max_entries: int, max_time: int):
        if max_entries <= 0:
            raise ValueError(f"expected capacity = {str(max_entries)} to be greater than 0")
        if max_time <= 0:
            raise ValueError(f"expected maximum_entry_age = {str(max_time)} to be greater than 0")
        self._capacity = max_entries
        self._maximum_entry_age = max_time
        self._data: OrderedDict[Key, Value] = OrderedDict()
        self.lock = Lock()

    def add(self, timestamp: Key, value: Value):
        """
        Adds the specified entry to the front of the queue.

        If the specified time is earlier than or equal to any existing item in the queue, a
        ValueError is thrown. Removes any entries which are older than the
        maximum allowed age. Removes an entry from the end if there are too many entries in the
        queue.

        Args:
            timestamp: the Timestamp to add as a key
            value: an associated value
        """
        with self.lock:
            latest_timestamp = self._latest_timestamp
            if latest_timestamp is not None and timestamp <= latest_timestamp:
                raise ValueError(
                    f"Provided timestamp {str(timestamp)} is not newer than most recent entry in "
                    + f"buffer at time {str(latest_timestamp)}. Only timestamps later than "
                    + "the most recent timestamp can be added."
                )

            self._data[timestamp] = value
            self._remove_expired_items(timestamp)

    def clear(self):
        """
        Clears the data queue.
        """
        with self.lock:
            self._data.clear()

    def search(self, timestamp: Key) -> Optional[Value]:
        """
        Finds the closest existing timestamp in the buffer.

        If the asked for timestamp is older then the oldest stored timestamp or newer then the
        newest, then None is returned. Otherwise it finds the
        closest timestamp-entry pair, which could be earlier or later. If both are equally close,
        it returns the later one.

        Args:
            timestamp: the Timestamp to search for
        Returns:
            An Optional value if it exists and None if the timestamp is too old or in the future
        """
        with self.lock:
            latest_timestamp = self._latest_timestamp
            oldest_timestamp = self._oldest_timestamp

            if len(self._data) == 0:
                return None
            if latest_timestamp is None or oldest_timestamp is None:
                return None
            if timestamp < oldest_timestamp or timestamp > latest_timestamp:
                return None
            key_list = list(self._data.keys())
            pos = bisect.bisect_left(key_list, timestamp)
            if pos == 0:
                return_value = self._data[key_list[0]]
            elif pos == len(key_list):
                return_value = self._data[key_list[-1]]
            else:
                earlier_t = key_list[pos - 1]
                later_t = key_list[pos]
                return_value = self._data[
                    earlier_t if abs(earlier_t - timestamp) < abs(later_t - timestamp) else later_t
                ]
            return return_value

    def apply(self, func: Callable[[Key], Any]) -> Collection[Any]:
        """
        Applies a lambda function operating on timestamps to every element in the buffer.

        Returns: a collection of the result of the lambda function
        """
        with self.lock:
            return_collection = [func(key) for key in self._data]
            return return_collection
    
    def locked_iter(self) -> LockedIterator[Key]:
        return LockedIterator[Key](self._data.keys(), self.lock)

    @property
    def _oldest_timestamp(self) -> Optional[Key]:
        """
        Returns: the oldest timestamp, None if there are no timestamps.
        """
        if len(self._data) == 0:
            return None
        return next(iter(self._data))

    @property
    def _latest_timestamp(self) -> Optional[Key]:
        """
        Returns: the latest timestamp, None if there are no timestamps.
        """
        if len(self._data) == 0:
            return None
        return next(reversed(self._data))

    # Helper method to remove all expired timestamps
    def _remove_expired_items(self, latest_timestamp: Key):
        while len(self._data) > self._capacity or (
            (oldest_timestamp := self._oldest_timestamp)
            and abs(latest_timestamp - oldest_timestamp) > Duration(self._maximum_entry_age)
        ):
            _, _ = self._data.popitem(last=False)

    @property
    def max_entries(self) -> int:
        """
        Property decorator.
        """
        return self._capacity

    @property
    def max_time(self) -> int:
        """
        Property decorator.
        """
        return self._maximum_entry_age

