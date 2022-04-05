from project_otto.time import Duration, TimeDomain
from project_otto.timestamps import Timestamp
from tests._test_utils.interval_timestamp_generator import IntervalTimestampGenerator


class FakeTD(TimeDomain):
    pass


class FakeTimestamp(Timestamp[FakeTD]):
    pass


def one_second_interval_generator() -> IntervalTimestampGenerator[FakeTimestamp]:
    return IntervalTimestampGenerator(
        FakeTimestamp(0), Duration(1_000_000), lambda x: FakeTimestamp(x)
    )
