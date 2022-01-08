"""
An empty abstract class TrackedTarget.

All the method besides the constructor will
throw a NotImplementedError exception. This class stores and updates
passed in position, time_stamp, velocity.
"""

from ._tracked_target import TrackedTarget

__all__ = ["TrackedTarget"]
