"""Target set relative to the camera position."""
from dataclasses import dataclass
from typing import Any, Generic, Optional, Set, TypeVar

import numpy as np

from project_otto.geometry.rectangle import IntRectangle
from project_otto.image import Frameset
from project_otto.spatial import Frame
from project_otto.time import Timestamp

from ._target import DetectedTargetPosition
from ._target_set import ImageDetectedTargetSet

_THRESHOLD_DEPTH_NAN = 0.7

InFrame = TypeVar("InFrame", bound="Frame")
TimeType = TypeVar("TimeType", bound="Timestamp[Any]")


def _median_depth(
    frameset: Frameset[InFrame, TimeType], rectangle: IntRectangle
) -> Optional[float]:
    depth_rect = frameset.subsection_depth(rectangle)
    if depth_rect.size == 0:
        return None
    proportion_nan = np.isnan(depth_rect).sum() / depth_rect.size
    if _THRESHOLD_DEPTH_NAN < proportion_nan:
        return None
    return float(np.nanmedian(depth_rect))


@dataclass
class CameraRelativeDetectedTargetSet(Generic[InFrame, TimeType]):
    """Set of targets at a certain timestamp, including their Positions in InFrame."""

    positions: Set[DetectedTargetPosition[InFrame]]
    timestamp: Timestamp[TimeType]

    @staticmethod
    def from_detected_rectangles(
        frameset: Frameset[InFrame, TimeType], target_set: ImageDetectedTargetSet
    ) -> "CameraRelativeDetectedTargetSet[InFrame, TimeType]":
        """
        Create a set of 3D target :class:`~project_otto.spatial.Position` relative to the camera.

        Args:
            frameset: A set of color and depth frames from the RealSense at a certain timestamp.
            target_set: Set of detected 2D target regions.
        """
        positions: Set[DetectedTargetPosition[InFrame]] = set()
        for target in target_set.plates:
            depth = _median_depth(frameset, target.rectangle)
            if depth is not None:
                positions.add(
                    DetectedTargetPosition(
                        target.color, frameset.point_to_position(target.rectangle.center, depth)
                    )
                )
        return CameraRelativeDetectedTargetSet(positions, frameset.time)
