from _interval_timestamp_generator import IntervalTimestampGenerator

from project_otto.time import Duration
from project_otto.timestamps import Timestamp


class MockTimestamp(Timestamp["MockTimestamp"]):
    pass


def one_second_interval_generator() -> IntervalTimestampGenerator[MockTimestamp]:
    return IntervalTimestampGenerator(MockTimestamp(0), interval=Duration(1_000_000))
