"""Target Containers."""
from dataclasses import dataclass
from typing import Set, Generic, TypeVar

from ._target import DetectedTargetRegion
from ..spatial import Frame

InFrame = TypeVar("InFrame", bound=Frame)


@dataclass
class ImageDetectedTargetSet(Generic[InFrame]):
    """
    Represents a set of detected targets.
    """

    plates: Set[DetectedTargetRegion]
