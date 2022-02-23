import abc
from typing import Any

import numpy as np
import numpy.typing as npt
import pytest
import pytorch_lightning as pl
import torch
from PIL import Image
from pytest import raises

from project_otto.configuration.deserialization import load_yaml_from_file
from project_otto.geometry import Point, Rectangle
from project_otto.image import Frameset
from project_otto.robomaster import TeamColor
from project_otto.spatial import Frame, Position
from project_otto.target_detector import (
    DetectedTargetRegion,
    DetectorConfiguration,
    LightningTargetDetector,
)
from project_otto.time import Timestamp

lightning_model_test = pytest.mark.lightning_model_test


class F(Frame):
    pass


class T(Timestamp["T"]):
    pass


class FS(Frameset[F, Any], metaclass=abc.ABCMeta):
    def position_to_point(self, pos: Position[Any]) -> Point[Any]:
        return Point(0, 0)

    def point_to_position(self, pt: Point[Any], depth: float) -> Position[Any]:
        return Position(0, 0, 0)


class DummyModel(pl.LightningModule):
    """Dummy model returns single peak at (0, 0)."""

    def forward(self, *args: Any, **kwargs: Any) -> torch.Tensor:
        x = torch.zeros(1, 7, 272, 480)
        x[0, 0, 0, 0] = 1
        return x


def test__init__succeeds():
    detector_config = load_yaml_from_file(
        "tests/target_detector/test_config.yaml", DetectorConfiguration
    )
    dummy_model = DummyModel()
    _ = LightningTargetDetector(detector_config, dummy_model)


def test__create_plate_set__nothing_yields_nothing():
    # Given
    target_heatmap = torch.zeros(480, 272)
    offset_map = torch.zeros(2, 480, 272)
    size_map = torch.zeros(2, 480, 272)
    detector_config = load_yaml_from_file(
        "tests/target_detector/test_config.yaml", DetectorConfiguration
    )
    dummy_model = DummyModel()
    detector = LightningTargetDetector(detector_config, dummy_model)

    # When
    plate_set = detector._create_plate_set(  # type: ignore[reportPrivateUsage]
        TeamColor.BLUE, target_heatmap, offset_map, size_map, 272, 480
    )

    # Then
    assert len(plate_set) == 0


def test__create_plate_set__one_peak_yields_one_plate():
    # Given
    target_heatmap = torch.zeros(480, 272)
    target_heatmap[0, 0] = 1
    offset_map = torch.zeros(2, 480, 272)
    size_map = torch.zeros(2, 480, 272)
    detector_config = load_yaml_from_file(
        "tests/target_detector/test_config.yaml", DetectorConfiguration
    )
    dummy_model = DummyModel()
    detector = LightningTargetDetector(detector_config, dummy_model)

    # When
    plate_set = detector._create_plate_set(  # type: ignore[reportPrivateUsage]
        TeamColor.BLUE, target_heatmap, offset_map, size_map, 272, 480
    )

    assert len(plate_set) == 1


def test__create_plate_set__one_peak_rectangle_correct():
    # Given
    target_heatmap = torch.zeros(272, 480)
    target_heatmap[0, 0] = 1
    offset_map = torch.zeros(2, 272, 480)
    offset_map[0, 0, 0] = 272 / 2
    offset_map[1, 0, 0] = 480 / 2
    size_map = torch.zeros(2, 272, 480)
    size_map[0, 0, 0] = 1
    size_map[1, 0, 0] = 1
    detector_config = load_yaml_from_file(
        "tests/target_detector/test_config.yaml", DetectorConfiguration
    )
    dummy_model = DummyModel()
    detector = LightningTargetDetector(detector_config, dummy_model)
    expected_plate = DetectedTargetRegion(
        1.0,
        TeamColor.BLUE,
        Rectangle(0, 0, 480, 272),
    )

    # When
    plate_set = detector._create_plate_set(  # type: ignore[reportPrivateUsage]
        TeamColor.BLUE, target_heatmap, offset_map, size_map, 272, 480
    )

    # Then
    assert expected_plate in plate_set


def test__detect_targets__pre_post_processing_one_peak_rectangle_correct():
    # Given
    frameset = FS(np.zeros((272, 480, 3), dtype=np.uint8), np.zeros((272, 480)), T(0), "intrinsics")
    detector_config = load_yaml_from_file(
        "tests/target_detector/test_config.yaml", DetectorConfiguration
    )
    dummy_model = DummyModel()
    detector = LightningTargetDetector(detector_config, dummy_model)

    # When
    with torch.no_grad():
        target_set = detector.detect_targets(frameset)

    # Then
    assert len(target_set.plates) == 1


def test__detect_targets__raises_error_on_wrong_color_frame_dims():
    # Given
    frameset = FS(np.zeros((272, 480), dtype=np.uint8), np.zeros((272, 480)), T(0), "intrinsics")
    detector_config = load_yaml_from_file(
        "tests/target_detector/test_config.yaml", DetectorConfiguration
    )
    dummy_model = DummyModel()
    detector = LightningTargetDetector(detector_config, dummy_model)

    # When
    with raises(ValueError) as exc_info:
        with torch.no_grad():
            _ = detector.detect_targets(frameset)

    # Then
    assert str(exc_info.value) == "Expected frame color array with 3 dimensions, got 2 dimensions."


def test__detect_targets__raises_error_on_wrong_color_frame_shape():
    # Given
    frameset = FS(np.zeros((272, 480, 2), dtype=np.uint8), np.zeros((272, 480)), T(0), "intrinsics")
    detector_config = load_yaml_from_file(
        "tests/target_detector/test_config.yaml", DetectorConfiguration
    )
    dummy_model = DummyModel()
    detector = LightningTargetDetector(detector_config, dummy_model)

    # When
    with raises(ValueError) as exc_info:
        with torch.no_grad():
            _ = detector.detect_targets(frameset)

    # Then
    assert (
        str(exc_info.value) == "Expected frame color array shape with 3 channels in index 2, got 2."
    )


def test__detect_targets__raises_error_on_incorrect_context():
    # Given
    frameset = FS(np.zeros((272, 480, 3)), np.zeros((272, 480)), T(0), "intrinsics")
    detector_config = load_yaml_from_file(
        "tests/target_detector/test_config.yaml", DetectorConfiguration
    )
    dummy_model = DummyModel()
    detector = LightningTargetDetector(detector_config, dummy_model)

    # When
    with raises(RuntimeError) as exc_info:
        _ = detector.detect_targets(frameset)

    # Then
    assert str(exc_info.value) == "Expected method to be run within torch.no_grad() context."


def test__create_plate_set__coordinates_outside_image_clamped_to_boundaries():
    # Given
    target_heatmap = torch.zeros(272, 480)
    target_heatmap[0, 0] = 1
    offset_map = torch.zeros(2, 272, 480)
    offset_map[0, 0, 0] = 272 / 2
    offset_map[1, 0, 0] = 480 / 2
    size_map = torch.zeros(2, 272, 480)
    size_map[0, 0, 0] = 1.1
    size_map[1, 0, 0] = 1.1
    detector_config = load_yaml_from_file(
        "tests/target_detector/test_config.yaml", DetectorConfiguration
    )
    dummy_model = DummyModel()
    detector = LightningTargetDetector(detector_config, dummy_model)
    expected_plate = DetectedTargetRegion(
        1.0,
        TeamColor.BLUE,
        Rectangle(0, 0, 480, 272),
    )

    # When
    plate_set = detector._create_plate_set(  # type: ignore[reportPrivateUsage]
        TeamColor.BLUE, target_heatmap, offset_map, size_map, 272, 480
    )

    # Then
    assert expected_plate in plate_set


@lightning_model_test
def test__detect_targets__detects_nothing_from_nothing():
    # Given
    frameset = FS(np.zeros((272, 480, 3)), np.zeros((272, 480)), T(0), "intrinsics")
    detector_config = load_yaml_from_file(
        "tests/target_detector/test_config.yaml", DetectorConfiguration
    )
    detector = LightningTargetDetector.from_weights_checkpoint(detector_config)

    # When
    with torch.no_grad():
        target_set = detector.detect_targets(frameset)

    # Then
    assert len(target_set.plates) == 0


@lightning_model_test
def test__detect_targets__detects_one_blue_plate_from_image_0007269():
    # Given
    img = Image.open("tests/target_detector/image-0007269.jpg")
    img = img.resize((480, 272))
    color: npt.NDArray[np.uint8] = np.array(img)
    frameset = FS(color, np.zeros((272, 480)), T(0), "intrinsics")
    detector_config = load_yaml_from_file(
        "tests/target_detector/test_config.yaml", DetectorConfiguration
    )
    detector = LightningTargetDetector.from_weights_checkpoint(detector_config)

    # When
    with torch.no_grad():
        target_set = detector.detect_targets(frameset)

    # Then
    assert len(target_set.plates) == 1
    assert list(target_set.plates)[0].color == TeamColor.BLUE


@lightning_model_test
def test__detect_targets__detects_two_red_plates_from_image_0010452():
    # Given
    img = Image.open("tests/target_detector/image-0010452.jpg")
    img = img.resize((480, 272))
    color: npt.NDArray[np.uint8] = np.array(img)
    frameset = FS(color, np.zeros((272, 480)), T(0), "intrinsics")
    detector_config = load_yaml_from_file(
        "tests/target_detector/test_config.yaml", DetectorConfiguration
    )
    detector = LightningTargetDetector.from_weights_checkpoint(detector_config)

    # When
    with torch.no_grad():
        target_set = detector.detect_targets(frameset)
    plate_list = list(target_set.plates)
    num_red = 0
    for plate in plate_list:
        if plate.color == TeamColor.RED:
            num_red += 1

    # Then
    assert len(target_set.plates) == 3
    assert num_red == 2
