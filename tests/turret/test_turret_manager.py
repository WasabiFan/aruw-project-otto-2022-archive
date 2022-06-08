import abc
import os
from dataclasses import dataclass
from typing import Any, Optional
from unittest import mock

import numpy as np
import numpy.typing as npt
from pytest import raises

from project_otto.application_config import (
    ApplicationConfiguration,
    CameraConfiguration,
    RealsenseConfig,
    TurretGeometryConfiguration,
)
from project_otto.config_deserialization import load_merged_yaml_from_files
from project_otto.data_logging import LogDirectorySelector, LogDirectorySelectorConfig, VideoDumper
from project_otto.frames import (
    ChassisOdometryReferencePointFrame,
    ChassisOrientedTurretBaseFrame,
    ColorCameraFrame,
    LauncherFrame,
    TurretReferencePointFrame,
    TurretYawReferencePointFrame,
)
from project_otto.geometry import Point
from project_otto.image import Frameset, FrameSource
from project_otto.spatial import Position, Transform
from project_otto.target_selection import TurretAngleLimitsConfiguration
from project_otto.time import TimeDomain, Timestamp
from project_otto.timestamps import JetsonTimestamp
from project_otto.turret import Turret, TurretId, init_cameras, init_turrets

IDENTITY_CONFIG = TurretGeometryConfiguration(
    Transform[ChassisOdometryReferencePointFrame, ChassisOrientedTurretBaseFrame].of_identity(),
    Position[TurretYawReferencePointFrame].of_origin(),
    Transform[TurretReferencePointFrame, ColorCameraFrame].of_identity(),
    Transform[ColorCameraFrame, ColorCameraFrame].of_identity(),
    Transform[TurretReferencePointFrame, LauncherFrame].of_identity(),
    TurretAngleLimitsConfiguration(0, 0, 0, 0),
)


@dataclass
class DummyFrameset(Frameset[ColorCameraFrame, JetsonTimestamp], metaclass=abc.ABCMeta):
    """Stuff"""

    def position_to_point(self, pos: Position[ColorCameraFrame]) -> Point[float]:
        """
        Projects a 3d position to a 2d point.
        """
        return Point(0, 0)

    def point_to_position(self, pt: Point[Any], depth: float) -> Position[ColorCameraFrame]:
        """
        Deprojects a 2d point with depth to a 3d position.
        """
        return Position[ColorCameraFrame](0, 0, 0)


@dataclass
class DummyFrameSource(FrameSource[ColorCameraFrame, JetsonTimestamp], metaclass=abc.ABCMeta):
    str: Optional[str]
    config: RealsenseConfig

    def wait_for_frames(self) -> DummyFrameset:
        """
        This method will block until a frameset is available, returning it.
        """
        return DummyFrameset(np.ndarray((0, 0)), np.ndarray((0, 0)), JetsonTimestamp(0), None)


class DummyVideoDumper(VideoDumper[Frameset[ColorCameraFrame, JetsonTimestamp]]):
    """
    Dummy video dumper is a placeholder for Video Dumper for unit testing.

    Dummy Video Dumper can be used during unit testing to prevent a module from actually saving
    frames to disk.
    """

    def _save_frame(
        self,
        color_frame: npt.NDArray[np.uint8],
        depth_frame: npt.NDArray[np.uint16],
        timestamp: Timestamp[TimeDomain],
    ):
        """
        Stub for saving frames to a video chunk.
        """
        pass


def test__init_cameras__multiple_cameras_in_config():
    # Given
    base_config_path = os.path.join(os.path.dirname(__file__), "../../base_config.yaml")
    local_config_path = os.path.join(os.path.dirname(__file__), "../test_local_config.yaml")
    config = load_merged_yaml_from_files(
        [local_config_path, base_config_path], ApplicationConfiguration
    )
    camera_1 = CameraConfiguration("0")
    camera_2 = CameraConfiguration("1")
    camera_3 = CameraConfiguration("2")
    config.cameras = {0: camera_1, 1: camera_2, 2: camera_3}

    # When
    cameras = init_cameras(config, DummyFrameSource.__call__)

    # Then
    assert len(cameras) == 3
    assert isinstance(cameras[0], DummyFrameSource)
    assert isinstance(cameras[1], DummyFrameSource)
    assert isinstance(cameras[2], DummyFrameSource)


def test__init_cameras__no_camera_config_creates_single():
    # Given
    base_config_path = os.path.join(os.path.dirname(__file__), "../../base_config.yaml")
    local_config_path = os.path.join(os.path.dirname(__file__), "../test_local_config.yaml")
    config = load_merged_yaml_from_files(
        [local_config_path, base_config_path], ApplicationConfiguration
    )
    config.cameras = None

    # When
    cameras = init_cameras(config, DummyFrameSource.__call__)

    # Then
    assert len(cameras) == 1
    assert isinstance(cameras[0], DummyFrameSource)


def test__init_cameras__multiple_cameras_out_of_order():
    # Given
    base_config_path = os.path.join(os.path.dirname(__file__), "../../base_config.yaml")
    local_config_path = os.path.join(os.path.dirname(__file__), "../test_local_config.yaml")
    config = load_merged_yaml_from_files(
        [local_config_path, base_config_path], ApplicationConfiguration
    )
    camera_1 = CameraConfiguration("1")
    camera_2 = CameraConfiguration("0")
    camera_3 = CameraConfiguration("3")
    config.cameras = {1: camera_1, 0: camera_2, 3: camera_3}

    # When
    cameras = init_cameras(config, DummyFrameSource.__call__)

    # Then
    assert len(cameras) == 3
    assert isinstance(cameras[1], DummyFrameSource)
    assert isinstance(cameras[0], DummyFrameSource)
    assert isinstance(cameras[3], DummyFrameSource)


def test__init_turrets__correct_number_of_turrets():
    # Given
    cameras = {
        0: DummyFrameSource("", RealsenseConfig()),
        1: DummyFrameSource("", RealsenseConfig()),
        2: DummyFrameSource("", RealsenseConfig()),
    }

    base_config_path = os.path.join(os.path.dirname(__file__), "../../base_config.yaml")
    local_config_path = os.path.join(os.path.dirname(__file__), "../test_local_config.yaml")
    config = load_merged_yaml_from_files(
        [local_config_path, base_config_path], ApplicationConfiguration
    )
    camera_1 = CameraConfiguration("1")
    camera_2 = CameraConfiguration("2")
    camera_3 = CameraConfiguration("3")
    config.cameras = {0: camera_1, 1: camera_2, 2: camera_3}

    config.turret_info = {0: IDENTITY_CONFIG, 1: IDENTITY_CONFIG, 2: IDENTITY_CONFIG}

    with mock.patch("os.listdir") as mocked_listdir:
        test_root = "test_root"
        test_prefix = "session"
        test_minimum_index_digits = 4
        symlink_name = "latest"
        log_config = LogDirectorySelectorConfig(
            test_root, test_prefix, test_minimum_index_digits, symlink_name
        )
        mocked_listdir.return_value = []
        log_directory_selector = LogDirectorySelector(log_config)

        # When
        turrets = init_turrets(
            config, cameras, None, log_directory_selector, DummyVideoDumper.__call__
        )

        # Then
        assert len(turrets) == 3
        assert isinstance(turrets[TurretId(0)], Turret)
        assert isinstance(turrets[TurretId(1)], Turret)
        assert isinstance(turrets[TurretId(2)], Turret)
        assert turrets[TurretId(0)] != turrets[TurretId(1)] != turrets[TurretId(2)]


def test__init_turrets__turret_camera_count_mismatch():
    # Given
    cameras = {
        0: DummyFrameSource("", RealsenseConfig()),
        1: DummyFrameSource("", RealsenseConfig()),
        2: DummyFrameSource("", RealsenseConfig()),
    }

    base_config_path = os.path.join(os.path.dirname(__file__), "../../base_config.yaml")
    local_config_path = os.path.join(os.path.dirname(__file__), "../test_local_config.yaml")
    config = load_merged_yaml_from_files(
        [local_config_path, base_config_path], ApplicationConfiguration
    )

    camera_1 = CameraConfiguration("1")
    camera_2 = CameraConfiguration("2")
    camera_3 = CameraConfiguration("3")
    config.cameras = {0: camera_1, 1: camera_2, 2: camera_3}
    config.turret_info = {0: IDENTITY_CONFIG}

    directory_selector = LogDirectorySelector(LogDirectorySelectorConfig("", "", 0, ""))

    with raises(ValueError) as exception:
        _ = init_turrets(config, cameras, None, directory_selector, DummyVideoDumper.__call__)

    assert str(exception.value) == "Config turret and camera ids don't match."


def test__init_turrets__turret_camera_id_mismatch():
    # Given
    cameras = {
        0: DummyFrameSource("", RealsenseConfig()),
        1: DummyFrameSource("", RealsenseConfig()),
        2: DummyFrameSource("", RealsenseConfig()),
    }

    base_config_path = os.path.join(os.path.dirname(__file__), "../../base_config.yaml")
    local_config_path = os.path.join(os.path.dirname(__file__), "../test_local_config.yaml")
    config = load_merged_yaml_from_files(
        [local_config_path, base_config_path], ApplicationConfiguration
    )

    camera_1 = CameraConfiguration("1")
    camera_2 = CameraConfiguration("2")
    camera_3 = CameraConfiguration("3")
    config.cameras = {0: camera_1, 1: camera_2, 3: camera_3}
    config.turret_info = {0: IDENTITY_CONFIG}

    directory_selector = LogDirectorySelector(LogDirectorySelectorConfig("", "", 0, ""))

    with raises(ValueError) as exception:
        _ = init_turrets(config, cameras, None, directory_selector, DummyVideoDumper.__call__)

    assert str(exception.value) == "Config turret and camera ids don't match."
