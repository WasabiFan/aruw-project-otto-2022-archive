import abc
from dataclasses import dataclass
from typing import Generic

from project_otto.image._frameset import FramesetType


@dataclass
class FrameSource(Generic[FramesetType], metaclass=abc.ABCMeta):
    r"""
    A source which can capture color and depth :py:class:`Frameset`\ s upon request.

    Args:
        None
    """

    @abc.abstractmethod
    def wait_for_frames(self) -> FramesetType:
        """
        This method will block until a frameset is available, returning it.
        """
        pass
