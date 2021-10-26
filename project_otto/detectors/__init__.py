"""Classes and interfaces relating to detecting targets."""

from ._target_detector import TargetDetector
from ._target_set import ImageDetectedTargetSet, Target

__all__ = ["ImageDetectedTargetSet", "Target", "TargetDetector"]
