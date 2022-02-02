"""Target Containers."""
from dataclasses import dataclass
from typing import Set

from ._target import DetectedTargetRegion


@dataclass
class ImageDetectedTargetSet:
    """
    Represents a set of detected targets.
    """

    plates: Set[DetectedTargetRegion]
