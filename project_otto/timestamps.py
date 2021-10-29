"""
Timestamp definitions specific to Project Otto.

Example::

    class TestTimestamp(Timestamp["TestTimestamp"]):
        pass
"""


from project_otto.time._timestamp import Timestamp


class FrameTimestamp(Timestamp["FrameTimestamp"]):
    """
    A timestamp representing the Jetson's clock.

    Subclass of Timestamp. Time is stored in floating point fractions of a second. See
    ._timestamp.py for documentation of methods.
    """

    pass


class OdometryTimestamp(Timestamp["OdometryTimestamp"]):
    """
    A timestamp representing the MCB clock.

    Subclass of Timestamp. Time is stored in floating point fractions of a second. See
    ._timestamp.py for documentation of methods.

    """

    pass
