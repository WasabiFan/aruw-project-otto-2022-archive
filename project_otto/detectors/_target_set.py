"""Target Containers."""
from dataclasses import dataclass
from typing import Set

from ._target import DetectedPlateRegion


@dataclass
class ImageDetectedTargetSet:
    """
    Represents a set of detected targets.
    """

    plates: Set[DetectedPlateRegion]
