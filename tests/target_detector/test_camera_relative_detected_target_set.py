import math

import numpy as np
import numpy.typing as npt

from project_otto.frames import ColorCameraFrame
from project_otto.spatial import Position
from project_otto.target_detector import TargetProjectionUncertaintyConfig
from project_otto.target_detector._camera_relative_detected_target_set import (
    _median_depth,  # pyright: ignore[reportPrivateUsage]
)
from project_otto.target_detector._camera_relative_detected_target_set import (
    _uncertainty_for_target,  # pyright: ignore[reportPrivateUsage]
)
from tests._test_utils import approx


def test__uncertainty__base_settings_at_one_meter():
    # Given
    position = Position[ColorCameraFrame](*[math.sqrt(1 / 3)] * 3)
    config = TargetProjectionUncertaintyConfig(2, 3)

    # When
    uncertainty = _uncertainty_for_target(position, config)

    # Then
    assert uncertainty.covariance == approx(np.diag([4, 9, 9]))


def test__uncertainty__base_settings_double_at_two_meters():
    # Given
    position = Position[ColorCameraFrame](*[math.sqrt(4 / 3)] * 3)
    config = TargetProjectionUncertaintyConfig(2, 3)

    # When
    uncertainty = _uncertainty_for_target(position, config)

    # Then
    assert uncertainty.covariance == approx(np.diag([16, 36, 36]))


"""
Matrix used to test for correct median with 0's and correct median
when proportion of 0's and NaN's is below the threshold constant.

Median = (10 + 32) / 2 = 21.0
"""
_ZEROS_AND_BELOW_THRESHOLD_MATRIX: npt.NDArray[np.uint16] = np.array(
    [
        [54, 100, np.NaN, 0, 0],
        [0, 0, 387, 0, 0],
        [0, 0, 32, 4, 0],
        [0, 2, 0, 6, 0],
        [0, 10, 0, 0, 0],
    ]
)


def test__median_depth__depth_rect_size_0():
    # Given empty matrix
    test_depth_rect: npt.NDArray[np.uint16] = np.array([])

    median_test_depth_rect = _median_depth(test_depth_rect)

    # Assure that median is not calculated
    assert median_test_depth_rect is None


def test__median_depth__proportion_above_threshold_depth():
    # Given matrix with 0's and NaN's above the threshold
    test_depth_rect: npt.NDArray[np.uint16] = np.array(
        [[1, np.NaN, 0, 0, 0], [0, 0, 0, 0, 0], [8, 0, 0, 0, 0], [0, 2, 0, 6, 8], [0, 0, 0, 15, 78]]
    )

    median_test_depth_rect = _median_depth(test_depth_rect)

    # Assure that the median is not calculated
    assert median_test_depth_rect is None


def test__median_depth__proportion_below_threshold_depth():
    # Given matrix with 0's and NaN's below the threshold
    test_depth_rect: npt.NDArray[np.uint16] = _ZEROS_AND_BELOW_THRESHOLD_MATRIX

    median_test_depth_rect = _median_depth(test_depth_rect)

    # Assure that a median is returned
    assert median_test_depth_rect is not None


def test__median_depth__correct_median_with_zeros():
    # Given a matrix with 0's
    test_depth_rect: npt.NDArray[np.uint16] = _ZEROS_AND_BELOW_THRESHOLD_MATRIX

    median_test_depth_rect = _median_depth(test_depth_rect)

    # Assure that the median is 21.0
    assert median_test_depth_rect == float((10 + 32) / 2)


def test__median_depth__correct_median_without_zeros():
    # Given a matrix with no 0's
    test_depth_rect: npt.NDArray[np.uint16] = np.array(
        [
            [1, 2, 3, 4, 5],
            [6, 7, 8, 9, 10],
            [11, 12, 13, 14, 15],
            [16, 17, 18, 19, 20],
            [21, 22, 23, 24, 26],
        ]
    )

    median_test_depth_rect = _median_depth(test_depth_rect)

    # Assure that median is 13.0
    assert median_test_depth_rect == 13.0
