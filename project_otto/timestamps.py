"""
Timestamp definitions specific to Project Otto.

Example::

    class TestTimestamp(Timestamp["TestTimestamp"]):
        pass
"""


import time

from project_otto.time._timestamp import Timestamp


class JetsonTimestamp(Timestamp["JetsonTimestamp"]):
    """
    A timestamp representing the Jetson's clock.

    Subclass of Timestamp. Time is stored in floating point fractions of a second. See
    ._timestamp.py for documentation of methods.
    """

    @classmethod
    def get_current_time(cls):
        """
        Creates a JetsonTimestamp at the current time.

        `clock_gettime` is only supported on UNIX systems.
        """
        seconds_from_epoch: float = time.clock_gettime(time.CLOCK_REALTIME) * 1000  # type: ignore
        return cls(int(seconds_from_epoch))


class OdometryTimestamp(Timestamp["OdometryTimestamp"]):
    """
    A timestamp representing the MCB clock.

    Subclass of Timestamp. Time is stored in floating point fractions of a second. See
    ._timestamp.py for documentation of methods.

    """

    pass
