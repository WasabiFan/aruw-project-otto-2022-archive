"""Target set relative to the camera position."""
from dataclasses import dataclass
from typing import Any, Optional, Set, TypeVar, Generic

import numpy as np

from project_otto.frames import ColorCameraFrame
from project_otto.geometry.rectangle import IntRectangle
from project_otto.image import Frameset
from project_otto.time import Timestamp
from project_otto.timestamps import JetsonTimestamp

from ._target import DetectedTargetPosition
from ._target_set import ImageDetectedTargetSet

_THRESHOLD_DEPTH_NAN = 0.7

InCameraFrame = TypeVar("InCameraFrame", bound=ColorCameraFrame)
TimeType = TypeVar("TimeType", bound="Timestamp[Any]")


def _median_depth(
    frameset: Frameset[ColorCameraFrame, TimeType], rectangle: IntRectangle
) -> Optional[float]:
    depth_rect = frameset.subsection_depth(rectangle)
    if depth_rect.size == 0:
        return None
    proportion_nan = np.isnan(depth_rect).sum() / depth_rect.size
    if _THRESHOLD_DEPTH_NAN < proportion_nan:
        return None
    return float(np.nanmedian(depth_rect))


@dataclass
class CameraRelativeDetectedTargetSet(Generic[InCameraFrame]):
    """Set of targets at a certain timestamp, including their Positions in InFrame."""

    positions: Set[DetectedTargetPosition[InCameraFrame]]
    timestamp: JetsonTimestamp

    @staticmethod
    def from_detected_rectangles(
        frameset: Frameset[InCameraFrame, JetsonTimestamp],
        target_set: ImageDetectedTargetSet[InCameraFrame],
    ) -> "CameraRelativeDetectedTargetSet[InCameraFrame]":
        """
        Create a set of 3D target :class:`~project_otto.spatial.Position` relative to the camera.

        Args:
            frameset: A set of color and depth frames from the RealSense at a certain timestamp.
            target_set: Set of detected 2D target regions.
        """
        positions: Set[DetectedTargetPosition[InCameraFrame]] = set()
        for target in target_set.plates:
            depth = _median_depth(frameset, target.rectangle)
            if depth is not None:
                positions.add(
                    DetectedTargetPosition(
                        target.color, frameset.point_to_position(target.rectangle.center, depth)
                    )
                )
        return CameraRelativeDetectedTargetSet(positions, frameset.time)
