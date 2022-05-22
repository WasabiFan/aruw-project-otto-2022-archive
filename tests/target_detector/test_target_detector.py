import abc
from typing import Any, Set

import numpy as np
import numpy.typing as npt
import pytest
import pytorch_lightning as pl
import torch
from PIL import Image
from pytest import raises

from project_otto.config_deserialization import load_yaml_from_file
from project_otto.geometry import Point, Rectangle
from project_otto.image import Frameset
from project_otto.robomaster import TeamColor
from project_otto.spatial import Frame, Position
from project_otto.target_detector import (
    DetectedTargetRegion,
    DetectorConfiguration,
    LightningTargetDetector,
)
from project_otto.time import TimeDomain, Timestamp

lightning_model_test = pytest.mark.lightning_model_test


class F1(Frame):
    pass


class F2(Frame):
    pass


class TD(TimeDomain):
    pass


class T(Timestamp[TD]):
    pass


class FS1(Frameset[F1, T], metaclass=abc.ABCMeta):
    def position_to_point(self, pos: Position[Any]) -> Point[Any]:
        return Point(0, 0)

    def point_to_position(self, pt: Point[Any], depth: float) -> Position[Any]:
        return Position(0, 0, 0)


class FS2(Frameset[F2, T], metaclass=abc.ABCMeta):
    def position_to_point(self, pos: Position[Any]) -> Point[Any]:
        return Point(0, 0)

    def point_to_position(self, pt: Point[Any], depth: float) -> Position[Any]:
        return Position(0, 0, 0)


class DummyModel(pl.LightningModule):
    """Dummy model returns single peaks at (:, 0, 0)."""

    def forward(self, *args: Any, **kwargs: Any) -> torch.Tensor:
        x = torch.zeros(args[0].size()[0], 7, 272, 480)
        x[:, 0, 0, 0] = 1
        return x


test_config = DetectorConfiguration(
    model_architecture_name="CenterNetSimple",
    weights_path="0f534e601ff5afd2fa08674f6007d054",
    gpus=0,
    precision="float",
    time_size=1,
    image_height=272,
    image_width=480,
    channel_count=3,
    confidence_threshold=0.5,
    duplicate_target_iou_threshold=0.5,
)


def test__deserialization__successful_deserialization():
    # When
    deserialized_config = load_yaml_from_file(
        "tests/target_detector/test_config.yaml", DetectorConfiguration
    )

    # Then
    assert deserialized_config == test_config


def test__init__succeeds():
    detector_config = load_yaml_from_file(
        "tests/target_detector/test_config.yaml", DetectorConfiguration
    )
    dummy_model = DummyModel()
    _ = LightningTargetDetector(detector_config, dummy_model)


def test__create_plate_set__nothing_yields_nothing():
    # Given
    target_heatmap = torch.zeros(1, 2, 480, 272)
    offset_map = torch.zeros(1, 2, 480, 272)
    size_map = torch.zeros(1, 2, 480, 272)
    dummy_model = DummyModel()
    detector = LightningTargetDetector(test_config, dummy_model)

    # When
    plate_sets = detector._create_plate_set(  # pyright: ignore[reportPrivateUsage]
        target_heatmap, offset_map, size_map, [(272, 480)]
    )

    # Then
    (plate_set_red,), (plate_set_blue,) = plate_sets
    assert len(plate_set_red) == 0
    assert len(plate_set_blue) == 0


def test__create_plate_set__one_peak_yields_one_plate():
    # Given
    target_heatmap = torch.zeros(1, 2, 480, 272)
    target_heatmap[0, 0, 0, 0] = 1
    offset_map = torch.zeros(1, 2, 480, 272)
    size_map = torch.zeros(1, 2, 480, 272)
    dummy_model = DummyModel()
    detector = LightningTargetDetector(test_config, dummy_model)

    # When
    plate_sets = detector._create_plate_set(  # pyright: ignore[reportPrivateUsage]
        target_heatmap, offset_map, size_map, [(272, 480)]
    )

    # Then
    (plate_set_red,), (plate_set_blue,) = plate_sets
    assert len(plate_set_red) == 1
    assert len(plate_set_blue) == 0


def test__create_plate_set__one_peak_rectangle_correct():
    # Given
    target_heatmap = torch.zeros(1, 2, 272, 480)
    target_heatmap[0, 0, 0, 0] = 1
    offset_map = torch.zeros(1, 2, 272, 480)
    offset_map[0, 0, 0, 0] = 272 / 2
    offset_map[0, 1, 0, 0] = 480 / 2
    size_map = torch.zeros(1, 2, 272, 480)
    size_map[0, 0, 0, 0] = 1
    size_map[0, 1, 0, 0] = 1
    dummy_model = DummyModel()
    detector = LightningTargetDetector(test_config, dummy_model)

    empty_set: Set[DetectedTargetRegion] = set()
    expected_plate_sets = (
        [{DetectedTargetRegion(1.0, TeamColor.RED, Rectangle(0, 0, 480, 272))}],
        [empty_set],
    )

    # When
    plate_sets = detector._create_plate_set(  # pyright: ignore[reportPrivateUsage]
        target_heatmap, offset_map, size_map, [(272, 480)]
    )

    # Then
    assert plate_sets == expected_plate_sets


def test__create_plate_set__two_framesets():
    # Given
    target_heatmap = torch.zeros(2, 2, 272, 480)
    target_heatmap[0, 0, 0, 0] = 1
    target_heatmap[1, 1, 0, 0] = 1
    offset_map = torch.zeros(2, 2, 272, 480)
    offset_map[0, 0, 0, 0] = 272 / 2
    offset_map[0, 1, 0, 0] = 480 / 2
    size_map = torch.zeros(2, 2, 272, 480)
    size_map[0, 0, 0, 0] = 1
    size_map[0, 1, 0, 0] = 1
    dummy_model = DummyModel()
    detector = LightningTargetDetector(test_config, dummy_model)

    empty_set: Set[DetectedTargetRegion] = set()
    expected_plate_sets = (
        [{DetectedTargetRegion(1.0, TeamColor.RED, Rectangle(0, 0, 480, 272))}, empty_set],
        [empty_set, {DetectedTargetRegion(1.0, TeamColor.BLUE, Rectangle(0, 0, 0, 0))}],
    )

    # When
    plate_sets = detector._create_plate_set(  # pyright: ignore[reportPrivateUsage]
        target_heatmap, offset_map, size_map, [(272, 480), (272, 480)]
    )

    # Then
    assert plate_sets == expected_plate_sets


def test__detect_targets__pre_post_processing_one_peak_rectangle_correct():
    # Given
    frameset1 = FS1(
        np.zeros((272, 480, 3), dtype=np.uint8),
        np.zeros((272, 480), dtype=np.uint16),
        T(0),
        "intrinsics",
    )
    dummy_model = DummyModel()
    detector = LightningTargetDetector(test_config, dummy_model)

    # When
    with torch.no_grad():
        (target_set,) = detector.detect_targets([frameset1])

    # Then
    assert len(target_set.plates) == 1


def test__detect_targets__two_framesets():
    # Given
    frameset1 = FS1(
        np.zeros((272, 480, 3), dtype=np.uint8),
        np.zeros((272, 480), dtype=np.uint16),
        T(0),
        "intrinsics",
    )
    frameset2 = FS2(
        np.zeros((272, 480, 3), dtype=np.uint8),
        np.zeros((272, 480), dtype=np.uint16),
        T(0),
        "intrinsics",
    )
    dummy_model = DummyModel()
    detector = LightningTargetDetector(test_config, dummy_model)
    framesets = [frameset1, frameset2]

    # When
    with torch.no_grad():
        target_sets = detector.detect_targets(framesets)

    # Then
    assert len(target_sets[0].plates) == 1
    assert len(target_sets[1].plates) == 1


def test__detect_targets__raises_error_on_wrong_color_frame_dims():
    # Given
    frameset = FS1(
        np.zeros((272, 480), dtype=np.uint8),
        np.zeros((272, 480), dtype=np.uint16),
        T(0),
        "intrinsics",
    )
    dummy_model = DummyModel()
    detector = LightningTargetDetector(test_config, dummy_model)

    # When
    with raises(ValueError) as exc_info:
        with torch.no_grad():
            _ = detector.detect_targets([frameset])

    # Then
    assert str(exc_info.value) == "Expected color frame array with 3 dimensions, got 2 dimensions."


def test__detect_targets__raises_error_on_wrong_color_frame_shape():
    # Given
    frameset = FS1(
        np.zeros((272, 480, 2), dtype=np.uint8),
        np.zeros((272, 480), dtype=np.uint16),
        T(0),
        "intrinsics",
    )
    dummy_model = DummyModel()
    detector = LightningTargetDetector(test_config, dummy_model)

    # When
    with raises(ValueError) as exc_info:
        with torch.no_grad():
            _ = detector.detect_targets([frameset])

    # Then
    assert (
        str(exc_info.value) == "Expected color frame array shape with 3 channels in index 2, got 2."
    )


def test__detect_targets__raises_error_on_incorrect_context():
    # Given
    frameset = FS1(
        np.zeros((272, 480, 3), dtype=np.uint8),
        np.zeros((272, 480), dtype=np.uint16),
        T(0),
        "intrinsics",
    )
    dummy_model = DummyModel()
    detector = LightningTargetDetector(test_config, dummy_model)

    # When
    with raises(RuntimeError) as exc_info:
        _ = detector.detect_targets([frameset])

    # Then
    assert str(exc_info.value) == "Expected method to be run within torch.no_grad() context."


def test__create_plate_set__coordinates_outside_image_clamped_to_boundaries():
    # Given
    target_heatmap = torch.zeros(1, 2, 272, 480)
    target_heatmap[0, 0, 0, 0] = 1
    offset_map = torch.zeros(1, 2, 272, 480)
    offset_map[0, 0, 0, 0] = 272 / 2
    offset_map[0, 1, 0, 0] = 480 / 2
    size_map = torch.zeros(1, 2, 272, 480)
    size_map[0, 0, 0, 0] = 1.1
    size_map[0, 1, 0, 0] = 1.1
    dummy_model = DummyModel()
    detector = LightningTargetDetector(test_config, dummy_model)

    empty_set: Set[DetectedTargetRegion] = set()
    expected_plate_sets = (
        [{DetectedTargetRegion(1.0, TeamColor.RED, Rectangle(0, 0, 480, 272))}],
        [empty_set],
    )

    # When
    plate_sets = detector._create_plate_set(  # pyright: ignore[reportPrivateUsage]
        target_heatmap, offset_map, size_map, [(272, 480)]
    )

    # Then
    assert expected_plate_sets == plate_sets


@lightning_model_test
def test__detect_targets__detects_nothing_from_nothing():
    # Given
    frameset = FS1(
        np.zeros((272, 480, 3), dtype=np.uint8),
        np.zeros((272, 480), dtype=np.uint16),
        T(0),
        "intrinsics",
    )
    detector = LightningTargetDetector.from_weights_checkpoint(test_config)

    # When
    with torch.no_grad():
        (target_set,) = detector.detect_targets([frameset])

    # Then
    assert len(target_set.plates) == 0


@lightning_model_test
def test__detect_targets__detects_one_blue_plate_from_image_0007269():
    # Given
    img = Image.open("image-0007269.jpg")
    img = img.resize((480, 272))
    color: npt.NDArray[np.uint8] = np.array(img)[:, :, [2, 1, 0]]  # type: ignore
    frameset = FS1(color, np.zeros((272, 480), dtype=np.uint16), T(0), "intrinsics")
    detector = LightningTargetDetector.from_weights_checkpoint(test_config)

    # When
    with torch.no_grad():
        (target_set,) = detector.detect_targets([frameset])

    # Then
    assert len(target_set.plates) == 1
    assert list(target_set.plates)[0].color == TeamColor.BLUE


@lightning_model_test
def test__detect_targets__detects_two_red_plates_from_image_0010452():
    # Given
    img = Image.open("image-0010452.jpg")
    img = img.resize((480, 272))
    color: npt.NDArray[np.uint8] = np.array(img)[:, :, [2, 1, 0]]  # type: ignore
    frameset = FS1(color, np.zeros((272, 480), dtype=np.uint16), T(0), "intrinsics")
    detector = LightningTargetDetector.from_weights_checkpoint(test_config)

    # When
    with torch.no_grad():
        (target_set,) = detector.detect_targets([frameset])
    plate_list = list(target_set.plates)
    num_red = 0
    for plate in plate_list:
        if plate.color == TeamColor.RED:
            num_red += 1

    # Then
    assert len(target_set.plates) == 3
    assert num_red == 2


@lightning_model_test
def test__detect_targets__full_test_two_plates_consistent_with_separate_calls():
    # Given
    img1 = Image.open("image-0010452.jpg")
    img1 = img1.resize((480, 272))
    img2 = Image.open("image-0007269.jpg")
    img2 = img2.resize((480, 262))
    color1: npt.NDArray[np.uint8] = np.array(img1)[:, :, [2, 1, 0]]  # type: ignore
    color2: npt.NDArray[np.uint8] = np.array(img2)[:, :, [2, 1, 0]]  # type: ignore
    frameset1 = FS1(color1, np.zeros((272, 480), dtype=np.uint16), T(0), "intrinsics")
    frameset2 = FS2(color2, np.zeros((272, 480), dtype=np.uint16), T(0), "intrinsics")
    detector = LightningTargetDetector.from_weights_checkpoint(test_config)

    # When
    with torch.no_grad():
        (target_set_1,) = detector.detect_targets([frameset1])
        (target_set_2,) = detector.detect_targets([frameset2])
        target_sets = detector.detect_targets([frameset1, frameset2])

    # Then
    assert target_sets == [target_set_1, target_set_2]
