from typing import Any

import pytest

from project_otto.time import (
    BufferEntryTooOldError,
    Duration,
    TimeDomain,
    Timestamp,
    TimestampedHistoryBuffer,
)


# Classes for testing
class TD(TimeDomain):
    pass


class T(Timestamp[TD]):
    pass


class D:
    def __init__(self, x: int, y: str):
        self.x = x
        self.y = y

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, self.__class__):
            return self.x == other.x and self.y == other.y
        return False


def test__init__correct_values_init_properly():
    # Given
    b = TimestampedHistoryBuffer[T, D](10, Duration(100))
    # When
    x = b.max_entries
    y = b.maximum_entry_age
    # Then
    assert x == 10 and y == Duration(100)


def test__init__negative_or_zero_capacity_raises_valueerror():
    # When
    with pytest.raises(ValueError) as exception1:
        _ = TimestampedHistoryBuffer[T, D](-10, Duration(100))
    with pytest.raises(ValueError) as exception2:
        _ = TimestampedHistoryBuffer[T, D](0, Duration(100))
    with pytest.raises(ValueError) as exception3:
        _ = TimestampedHistoryBuffer[T, D](0, Duration(0))
    # Then
    assert str(exception1.value) == "max_entries must be greater than 0, got -10"
    assert str(exception2.value) == "max_entries must be greater than 0, got 0"
    assert str(exception3.value) == "max_entries must be greater than 0, got 0"


def test__init__negative_or_zero_max_time_raises_valueerror():
    # When
    with pytest.raises(ValueError) as exception1:
        _ = TimestampedHistoryBuffer[T, D](10, Duration(-100))
    with pytest.raises(ValueError) as exception2:
        _ = TimestampedHistoryBuffer[T, D](10, Duration(0))
    # Then
    assert str(exception1.value) == "maximum_entry_age must be greater than 0, got -100 us"
    assert str(exception2.value) == "maximum_entry_age must be greater than 0, got 0 us"


def test__add__correct_values_no_overfill():
    # Given
    b = TimestampedHistoryBuffer[T, D](10, Duration(100))
    t = []
    for i in range(5):
        b.add(T(i), D(i, str(i)))
        t.append(T(i))
    # When
    times = b.apply(lambda t: t)
    # Then
    assert len(times) == 5
    assert times == t


def test__add__correct_values_too_many_entries():
    # Given
    b = TimestampedHistoryBuffer[T, D](10, Duration(100))
    t = []
    for i in range(15):
        b.add(T(i), D(i, str(i)))
        t.append(T(i))
    # When
    times = b.apply(lambda t: t)
    # Then
    assert len(times) == 10
    assert times == t[5:15]


def test__add__correct_values_too_old():
    # Given
    b = TimestampedHistoryBuffer[T, D](100, Duration(10))
    t = []
    for i in range(15):
        b.add(T(i), D(i, str(i)))
        t.append(T(i))
    # When
    times = b.apply(lambda t: t)
    # Then
    assert len(times) == 11
    assert times == t[4:15]


def test__add__too_old_values():
    # Given
    b = create_simple_buffer(10, 5, 1, Duration(100))
    # When
    with pytest.raises(
        BufferEntryTooOldError
    ) as exception1:  # pyright: ignore[reportUnknownVariableType]
        b.add(T(3), D(3, str(3)))
    # Then
    assert (
        str(exception1.value)
        == "Provided entry with timestamp 3 us is not newer than existing latest timestamp 14 us"
    )


def test__search__correctly_finds_existing_value():
    # Given
    b = create_simple_buffer(10, 0, 3, Duration(40))
    b2 = create_simple_buffer(15, 5, 1, Duration(20))
    # When
    d0 = b.search(T(12))
    d1 = b.search(T(15))
    d2 = b.search(T(27))
    d3 = b2.search(T(8))
    d4 = b2.search(T(11))
    d5 = b2.search(T(13))

    # Then
    assert all(d is not None for d in [d0, d1, d2, d3, d4, d5])
    assert (
        d0 == D(12, "12")
        and d1 == D(15, "15")
        and d2 == D(27, "27")
        and d3 == D(8, "8")
        and d4 == D(11, "11")
        and d5 == D(13, "13")
    )


def test__search__correctly_finds_approximate_value():
    # Given
    b = create_simple_buffer(10, 0, 4, Duration(100))
    b2 = create_simple_buffer(5, 0, 4, Duration(100))
    # When
    d0 = b.search(T(9))
    d1 = b.search(T(11))
    d2 = b.search(T(14))
    d3 = b2.search(T(4))
    d4 = b2.search(T(5))
    d5 = b2.search(T(6))
    d6 = b2.search(T(7))
    d7 = b2.search(T(8))
    # Then
    assert all(d is not None for d in [d0, d1, d2, d3, d4, d5, d6, d7])
    assert (
        d0 == D(8, "8")
        and d1 == D(12, "12")
        and d2 == D(16, "16")
        and d3 == D(4, "4")
        and d3 == d4
        and d5 == D(8, "8")
        and d5 == d6 == d7
    )


def test__search__empty_list_returns_none():
    # Given
    b = TimestampedHistoryBuffer[T, D](10, Duration(10))
    # When
    d0 = b.search(T(5))
    # Then
    assert d0 is None


def test__search__too_old_or_young_returns_none():
    # Given
    b = create_simple_buffer(10, 9, 3, Duration(40))
    # When
    d0 = b.search(T(5))
    d1 = b.search(T(45))
    # Then
    assert d0 is None and d1 is None


def test__search__first_last():
    # Given
    b = create_simple_buffer(5, 0, 3, Duration(40))
    # When
    d0 = b.search(T(0))
    d1 = b.search(T(12))
    # first = b.oldest_timestamp()
    # last = b.latest_timestamp()
    # Then
    assert d0 is not None and d1 is not None
    assert d0 == D(0, "0") and d1 == D(12, "12")


# Creates a buffer of values to run tests on
def create_simple_buffer(
    num_entries: int, starting_value: int, step: int, max_time: Duration
) -> TimestampedHistoryBuffer[T, D]:
    b = TimestampedHistoryBuffer[T, D](num_entries, max_time)
    for i in range(starting_value, starting_value + num_entries * step, step):
        b.add(T(i), D(i, str(i)))
    return b
