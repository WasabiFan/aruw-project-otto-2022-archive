"""Classes and interfaces relating to detecting targets."""

from ._camera_relative_detected_target_set import CameraRelativeDetectedTargetSet
from ._config import DetectorConfiguration
from ._target import DetectedTargetPosition, DetectedTargetRegion
from ._target_detector import LightningTargetDetector, TargetDetector
from ._target_prune_configuration import TargetPruneConfiguration
from ._target_set import ImageDetectedTargetSet
from ._world_detected_target_set import MissingOdometryDataError, WorldDetectedTargetSet

__all__ = [
    "CameraRelativeDetectedTargetSet",
    "DetectorConfiguration",
    "DetectedTargetPosition",
    "DetectedTargetRegion",
    "ImageDetectedTargetSet",
    "LightningTargetDetector",
    "MissingOdometryDataError",
    "TargetDetector",
    "TargetPruneConfiguration",
    "WorldDetectedTargetSet",
]
