import abc
from typing import Any, TypeVar
from unittest.mock import Mock, call

import numpy as np
import numpy.typing as npt

from project_otto.frames import ColorCameraFrame, WorldFrame
from project_otto.geometry import IntRectangle, Point
from project_otto.image import Frameset
from project_otto.robomaster import TeamColor
from project_otto.spatial import LinearUncertainty, MeasuredPosition, Position, Transform
from project_otto.target_detector import (
    CameraRelativeDetectedTargetSet,
    DetectedTargetRegion,
    ImageDetectedTargetSet,
    TargetProjectionUncertaintyConfig,
    WorldDetectedTargetSet,
)
from project_otto.time import Timestamp
from project_otto.timestamps import JetsonTimestamp, OdometryTimestamp

TimeType = TypeVar("TimeType", bound="Timestamp[Any]")


class FS1(Frameset[ColorCameraFrame, JetsonTimestamp], metaclass=abc.ABCMeta):
    def position_to_point(self, pos: Position[ColorCameraFrame]) -> Point[Any]:
        return Point(1, 1)

    def point_to_position(self, pt: Point[Any], depth: float) -> Position[ColorCameraFrame]:
        return Position(1, 1, 1)


class TransformProvider:
    @property
    def camera_frame_to_world_frame_transform(
        self,
    ) -> Transform[ColorCameraFrame, WorldFrame]:
        ...


def test_build_world_dts_success():
    # Given
    timestamp = JetsonTimestamp(0)
    camera_dts = create_camera_dts(timestamp)
    odometry_timestamp = OdometryTimestamp(2)
    tp = Mock(spec=TransformProvider)
    tp.camera_frame_to_world_frame_transform.apply_to_measured_position.return_value = (
        MeasuredPosition(Position(2, 2, 2), LinearUncertainty.from_variances(1.5, 1.5, 1.5))
    )

    # When
    world_dts = WorldDetectedTargetSet.from_camera_relative(camera_dts, tp, odometry_timestamp)

    # Then
    tp.camera_frame_to_world_frame_transform.apply_to_measured_position.assert_has_calls(
        [call(pos.measurement) for pos in camera_dts.positions]
    )
    assert world_dts.jetson_timestamp == timestamp
    assert world_dts.odometry_timestamp == odometry_timestamp
    assert all(
        [
            expected.color == actual.color
            and actual.measurement.position == Position(2, 2, 2)
            and actual.measurement.uncertainty.covariance.tolist()
            == LinearUncertainty.from_variances(1.5, 1.5, 1.5).covariance.tolist()
            for expected, actual in zip(camera_dts.positions, world_dts.positions)
        ]
    )


def create_camera_dts(timestamp: JetsonTimestamp) -> CameraRelativeDetectedTargetSet:
    color_arr = create_dummy_color_array()
    depth_arr = create_dummy_depth_array()
    frameset = FS1(color_arr, depth_arr, timestamp, "intrinsics")
    target_set = ImageDetectedTargetSet(
        {DetectedTargetRegion(1.0, TeamColor.RED, IntRectangle(0, 0, 1, 1))}
    )
    return CameraRelativeDetectedTargetSet.from_detected_rectangles(
        frameset, target_set, TargetProjectionUncertaintyConfig(0.001, 0.035)
    )


def create_dummy_color_array() -> npt.NDArray[np.uint8]:
    result: npt.NDArray[np.uint8] = np.ones(shape=(3, 3), dtype=np.uint8)
    return result


def create_dummy_depth_array() -> npt.NDArray[np.uint16]:
    result: npt.NDArray[np.uint16] = np.ones(shape=(3, 3), dtype=np.uint16)
    return result
