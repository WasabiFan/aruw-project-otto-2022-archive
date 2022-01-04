"""Classes and interfaces relating to detecting targets."""

from ._camera_relative_detected_target_set import CameraRelativeDetectedTargetSet
from ._target import DetectedTargetPosition, DetectedTargetRegion
from ._target_detector import TargetDetector
from ._target_prune_configuration import TargetPruneConfiguration
from ._target_set import ImageDetectedTargetSet

__all__ = [
    "CameraRelativeDetectedTargetSet",
    "ImageDetectedTargetSet",
    "DetectedTargetPosition",
    "DetectedTargetRegion",
    "TargetDetector",
    "TargetPruneConfiguration",
]
