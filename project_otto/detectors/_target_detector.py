"""Interface to define a detector of targets from a set of frames."""

from abc import ABC, abstractmethod

from project_otto.camera import Frameset

from ._target_set import ImageDetectedTargetSet


class TargetDetector(ABC):
    """
    Interface that takes in a :class:`~project_otto.camera.Frameset` and outputs a set of targets.
    """

    @abstractmethod
    def frameset_to_target_container(self, frameset: Frameset) -> ImageDetectedTargetSet:
        """
        Given a set of frames, detect targets and return a set of the targets that were detected.

        Args:
            frameset: A :class:`~project_otto.camera.Frameset` of image frames.
        """
        pass
