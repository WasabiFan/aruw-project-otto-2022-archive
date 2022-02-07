"""Target set in the world frame."""
from dataclasses import dataclass
from typing import Any, Generic, Set, TypeVar

from project_otto.frames import WorldFrame
from project_otto.time import Timestamp
from project_otto.timestamps import OdometryTimestamp
from project_otto.transform_providers import CameraFrameToWorldFrameTransformProvider

from ._camera_relative_detected_target_set import CameraRelativeDetectedTargetSet
from ._target import DetectedTargetPosition

TimeType = TypeVar("TimeType", bound="Timestamp[Any]")


@dataclass
class WorldDetectedTargetSet(Generic[TimeType]):
    """
    Target set of target regions in the world frame.
    """

    positions: Set[DetectedTargetPosition[WorldFrame]]
    jetson_timestamp: TimeType
    odometry_timestamp: OdometryTimestamp

    @staticmethod
    def from_camera_relative(
        camera_relative_target_set: CameraRelativeDetectedTargetSet[TimeType],
        to_world_transform_provider: CameraFrameToWorldFrameTransformProvider,
        odometry_timestamp: OdometryTimestamp,
    ) -> "WorldDetectedTargetSet[TimeType]":
        """
        Converts a set of targets detected in the frame relative to the camera to the world frame.

        Args:
            camera_relative_target_set: Set of detected target positions in the camera frame
            to_world_transform_provider: Guaranteed provider of transform from camera frame to world
            odometry_timestamp: timestamp to which the given transform provider corresponds
        """
        jetson_timestamp = camera_relative_target_set.timestamp
        to_world_transform = to_world_transform_provider.camera_frame_to_world_frame_transform

        positions = set(
            (
                DetectedTargetPosition(
                    target.color,
                    to_world_transform.apply_to_position(target.position),
                )
                for target in camera_relative_target_set.positions
            )
        )

        return WorldDetectedTargetSet[TimeType](positions, jetson_timestamp, odometry_timestamp)
