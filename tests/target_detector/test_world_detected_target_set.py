import abc
from typing import Any, TypeVar
from unittest.mock import Mock, call

import numpy as np
import numpy.typing as npt
import pytest

from project_otto.frames import ColorCameraFrame, WorldFrame
from project_otto.geometry import IntRectangle, Point
from project_otto.image import Frameset
from project_otto.odometry import OdometryState
from project_otto.robomaster import TeamColor
from project_otto.spatial import Orientation, Position, Transform
from project_otto.target_detector import (
    CameraRelativeDetectedTargetSet,
    DetectedTargetRegion,
    ImageDetectedTargetSet,
    MissingOdometryDataError,
    WorldDetectedTargetSet,
)
from project_otto.time import Timestamp, TimestampedHistoryBuffer
from project_otto.timestamps import OdometryTimestamp

TimeType = TypeVar("TimeType", bound="Timestamp[Any]")


class T1(Timestamp["T1"]):
    pass


class FS1(Frameset[ColorCameraFrame, TimeType], metaclass=abc.ABCMeta):
    def position_to_point(self, pos: Position[ColorCameraFrame]) -> Point[Any]:
        return Point(1, 1)

    def point_to_position(self, pt: Point[Any], depth: float) -> Position[ColorCameraFrame]:
        return Position(1, 1, 1)


class TransformProvider:
    @property
    def camera_relative_to_world_relative_transform(
        self,
    ) -> Transform[ColorCameraFrame, WorldFrame]:
        ...


def test_build_world_dts_success():
    # Given
    timestamp = T1(1)
    camera_dts = create_camera_dts(timestamp)
    buffer: TimestampedHistoryBuffer[T1, OdometryState] = TimestampedHistoryBuffer(1, 2)
    odometry_timestamp = OdometryTimestamp(2)
    odometry_state = OdometryState(Position(1, 1, 1), Orientation(1, 1, 1, 1), odometry_timestamp)
    buffer.add(timestamp, odometry_state)
    tp = Mock(spec=TransformProvider)
    tp.camera_relative_to_world_relative_transform.apply_to_position.return_value = Position(
        2, 2, 2
    )

    # When
    world_dts = WorldDetectedTargetSet.from_camera_relative(camera_dts, buffer, tp)

    # Then
    tp.camera_relative_to_world_relative_transform.apply_to_position.assert_has_calls(
        [call(pos.position) for pos in camera_dts.positions]
    )
    assert world_dts.jetson_timestamp == timestamp
    assert world_dts.odometry_timestamp == odometry_timestamp
    assert all(
        [
            expected.color == actual.color and actual.position == Position(2, 2, 2)
            for expected, actual in zip(camera_dts.positions, world_dts.positions)
        ]
    )


def test_build_world_dts_missing_odometry():
    # Given
    timestamp = T1(1)
    camera_dts = create_camera_dts(timestamp)
    buffer: TimestampedHistoryBuffer[T1, OdometryState] = TimestampedHistoryBuffer(1, 2)

    # Then
    with pytest.raises(
        MissingOdometryDataError,
        match="Error: Frameset received with no matching odometry state. "
        + f"Jetson timestamp: {timestamp}",
    ):
        # When
        _ = WorldDetectedTargetSet.from_camera_relative(camera_dts, buffer, TransformProvider())


def create_camera_dts(timestamp: TimeType) -> CameraRelativeDetectedTargetSet[TimeType]:
    color_arr = create_dummy_color_array()
    depth_arr = create_dummy_depth_array()
    frameset = FS1(color_arr, depth_arr, timestamp, "intrinsics")
    target_set = ImageDetectedTargetSet(
        {DetectedTargetRegion(TeamColor.RED, IntRectangle(0, 0, 1, 1))}
    )
    return CameraRelativeDetectedTargetSet.from_detected_rectangles(frameset, target_set)


def create_dummy_color_array() -> npt.NDArray[np.uint8]:
    result: npt.NDArray[np.uint8] = np.ones(shape=(3, 3), dtype=np.uint8)
    return result


def create_dummy_depth_array() -> npt.NDArray[np.uint16]:
    result: npt.NDArray[np.uint16] = np.ones(shape=(3, 3), dtype=np.uint16)
    return result
