"""Interface to define a detector of targets from a set of frames."""

from abc import ABC, abstractmethod
from typing import Any

from project_otto.image import Frameset
from project_otto.spatial import Frame
from project_otto.time import Timestamp

from ._target_set import ImageDetectedTargetSet


class TargetDetector(ABC):
    """
    Interface that takes in a :class:`~project_otto.image.Frameset` and outputs a set of targets.
    """

    @abstractmethod
    def detect_targets(self, frameset: Frameset[Frame, Timestamp[Any]]) -> ImageDetectedTargetSet:
        """
        Given a set of frames, detect targets and return a set of the targets that were detected.

        Args:
            frameset: A :class:`~project_otto.image.Frameset` of image frames.
        """
        pass
