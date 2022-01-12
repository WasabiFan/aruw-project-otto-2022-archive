"""Target set in the world frame."""
from dataclasses import dataclass
from typing import Any, Generic, Set, TypeVar

from project_otto.frames import WorldFrame
from project_otto.odometry import OdometryState
from project_otto.time import Timestamp, TimestampedHistoryBuffer
from project_otto.timestamps import OdometryTimestamp
from project_otto.transform_providers import CameraRelativeToWorldRelativeTransformProvider

from ._camera_relative_detected_target_set import CameraRelativeDetectedTargetSet
from ._target import DetectedTargetPosition

TimeType = TypeVar("TimeType", bound="Timestamp[Any]")


@dataclass
class WorldDetectedTargetSet(Generic[TimeType]):
    """
    Target set of target regions in the world frame.
    """

    positions: Set[DetectedTargetPosition[WorldFrame]]
    jetson_timestamp: Timestamp[TimeType]
    odometry_timestamp: OdometryTimestamp

    @staticmethod
    def from_camera_relative(
        camera_relative_target_set: CameraRelativeDetectedTargetSet[TimeType],
        odometry_buffer: TimestampedHistoryBuffer[TimeType, OdometryState],
        to_world_transform_provider: CameraRelativeToWorldRelativeTransformProvider,
    ) -> "WorldDetectedTargetSet[TimeType]":
        """
        Converts a set of targets detected in the frame relative to the camera to the world frame.

        Args:
            camera_relative_target_set: Set of detected target positions in the camera frame
            odometry_buffer: Buffer of jetson timestamps to odometry states
            to_world_transform_provider: Guaranteed provider of transform from camera frame to world

        Raises:
            MissingOdometryDataError if odometry data is missing for the given jetson timestamp
        """
        jetson_timestamp = camera_relative_target_set.timestamp
        odometry_state = odometry_buffer.search(jetson_timestamp)
        if odometry_state is None:
            raise MissingOdometryDataError(jetson_timestamp)
        to_world_transform = to_world_transform_provider.camera_relative_to_world_relative_transform
        positions = set(
            (
                DetectedTargetPosition(
                    target.color,
                    to_world_transform.apply_to_position(target.position),
                )
                for target in camera_relative_target_set.positions
            )
        )
        return WorldDetectedTargetSet(positions, jetson_timestamp, odometry_state.timestamp)


class MissingOdometryDataError(ValueError):
    """Exception raised when odometry data matching the given timestamp is not found."""

    def __init__(self, timestamp: Timestamp[Any]):
        super().__init__(
            "Error: Frameset received with no matching odometry state. "
            + f"Jetson timestamp: {timestamp}"
        )
