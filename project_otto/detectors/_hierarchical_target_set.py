"""Hierarchical Target Containers."""
from dataclasses import dataclass
from typing import Set

from ._target import DetectedPlateRegion
from ._target_set import ImageDetectedTargetSet


@dataclass
class HierarchicalImageDetectedTargetSet:
    """
    Represents a set of detected targets, with a hiearchial relationship.
    """

    plates: Set[DetectedPlateRegion]

    @staticmethod
    def construct_hierarchy(
        targets: ImageDetectedTargetSet,
    ) -> "HierarchicalImageDetectedTargetSet":
        """
        Constructs a target set with hiearchial relationships from a non-hiearchial set of targets.
        """
        return HierarchicalImageDetectedTargetSet(targets.plates)
