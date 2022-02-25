"""Target Containers."""
from dataclasses import dataclass
from typing import Set, TypeVar

from ..spatial import Frame
from ._target import DetectedTargetRegion

InFrame = TypeVar("InFrame", bound=Frame)


@dataclass
class ImageDetectedTargetSet:
    """
    Represents a set of detected targets.
    """

    plates: Set[DetectedTargetRegion]
