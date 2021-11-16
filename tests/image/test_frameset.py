import abc
from typing import Any

import numpy as np
import numpy.typing as npt
import pytest

from project_otto.geometry import Point, Rectangle
from project_otto.image import Frameset
from project_otto.spatial import Frame, Position
from project_otto.time import Timestamp


# Frame types for testing
class F1(Frame):
    pass


class F2(Frame):
    pass


# Timestamp types for testing
class T(Timestamp["T"]):
    pass


# Frameset implementations for testing
class FS1(Frameset[F1, Any], metaclass=abc.ABCMeta):
    def position_to_point(self, pos: Position[Any]) -> Point[Any]:
        return Point(1, 1)

    def point_to_position(self, pt: Point[Any], depth: float) -> Position[Any]:
        return Position(1, 1, 1)


class FS2(Frameset[F2, Any], metaclass=abc.ABCMeta):
    def position_to_point(self, pos: Position[Any]) -> Point[Any]:
        return Point(1, 1)

    def point_to_position(self, pt: Point[Any], depth: float) -> Position[Any]:
        return Position(1, 1, 1)


# TESTS
def test_subsection_color_extract_empty_rectangle():
    # Given
    color_arr: npt.NDArray[np.uint8] = np.ones(shape=(3, 3), dtype=np.uint8)
    depth_arr: npt.NDArray[np.uint16] = np.ones(shape=(3, 3), dtype=np.uint16)
    color_arr[1, 1] = 0
    f1 = FS1(color_arr, depth_arr, T(1), "intrinsics")

    # When
    sub = f1.subsection_color(Rectangle(1, 1, 1, 1))

    # Then
    assert sub.shape == (0, 0)


def test__subsection_color_extract_center_pixel():
    # Given
    color_arr: npt.NDArray[np.uint8] = np.ones(shape=(3, 3), dtype=np.uint8)
    depth_arr: npt.NDArray[np.uint16] = np.ones(shape=(3, 3), dtype=np.uint16)
    color_arr[1, 1] = 0
    f1 = FS1(color_arr, depth_arr, T(1), "intrinsics")

    # When
    sub = f1.subsection_color(Rectangle(1, 1, 2, 2))

    # Then
    assert sub.shape == (1, 1)
    assert sub[0, 0] == 0


def test__subsection_color_extract_top_left_pixel():
    # Given
    color_arr: npt.NDArray[np.uint8] = np.ones(shape=(3, 3), dtype=np.uint8)
    depth_arr: npt.NDArray[np.uint16] = np.ones(shape=(3, 3), dtype=np.uint16)
    color_arr[0, 0] = 0
    f1 = FS1(color_arr, depth_arr, T(1), "intrinsics")

    # When
    sub = f1.subsection_color(Rectangle(0, 0, 1, 1))

    # Then
    assert sub.shape == (1, 1)
    assert sub[0, 0] == 0


def test__subsection_color_out_of_bounds_lt_x():
    # Given
    color_arr: npt.NDArray[np.uint8] = np.ones(shape=(3, 3), dtype=np.uint8)
    depth_arr: npt.NDArray[np.uint16] = np.ones(shape=(3, 3), dtype=np.uint16)
    color_arr[1, 1] = 0
    f1 = FS1(color_arr, depth_arr, T(1), "intrinsics")

    # When
    with pytest.raises(IndexError) as exception:
        _ = f1.subsection_color(Rectangle(-1, 0, 2, 2))

    # Then
    assert str(exception.value) == "Expected non-negative x0, got -1"


def test__subsection_color_out_of_bounds_gt_x():
    # Given
    color_arr: npt.NDArray[np.uint8] = np.ones(shape=(3, 3), dtype=np.uint8)
    depth_arr: npt.NDArray[np.uint16] = np.ones(shape=(3, 3), dtype=np.uint16)
    color_arr[1, 1] = 0
    f1 = FS1(color_arr, depth_arr, T(1), "intrinsics")

    # When
    with pytest.raises(IndexError) as exception:
        _ = f1.subsection_color(Rectangle(0, 0, 5, 2))

    # Then
    assert str(exception.value) == "Expected x1 less/equal than 3, got 5"


def test__subsection_color_out_of_bounds_lt_y():
    # Given
    color_arr: npt.NDArray[np.uint8] = np.ones(shape=(3, 3), dtype=np.uint8)
    depth_arr: npt.NDArray[np.uint16] = np.ones(shape=(3, 3), dtype=np.uint16)
    color_arr[1, 1] = 0
    f1 = FS1(color_arr, depth_arr, T(1), "intrinsics")

    # When
    with pytest.raises(IndexError) as exception:
        _ = f1.subsection_color(Rectangle(0, -1, 2, 2))

    # Then
    assert str(exception.value) == "Expected non-negative y0, got -1"


def test__subsection_color_out_of_bounds_gt_y():
    # Given
    color_arr: npt.NDArray[np.uint8] = np.ones(shape=(3, 3), dtype=np.uint8)
    depth_arr: npt.NDArray[np.uint16] = np.ones(shape=(3, 3), dtype=np.uint16)
    color_arr[1, 1] = 0
    f1 = FS1(color_arr, depth_arr, T(1), "intrinsics")

    # When
    with pytest.raises(IndexError) as exception:
        _ = f1.subsection_color(Rectangle(0, 0, 2, 5))

    # Then
    assert str(exception.value) == "Expected y1 less/equal than 3, got 5"


def test__subsection_color_extract_center_row():
    # Given
    color_arr: npt.NDArray[np.uint8] = np.ones(shape=(3, 3), dtype=np.uint8)
    depth_arr: npt.NDArray[np.uint16] = np.ones(shape=(3, 3), dtype=np.uint16)
    color_arr[1, :] = 0
    f1 = FS1(color_arr, depth_arr, T(1), "intrinsics")

    # When
    sub = f1.subsection_color(Rectangle(0, 1, 3, 2))

    # Then
    assert sub.shape == (1, 3)
    assert sub[0, 0] == 0 and sub[0, 1] == 0 and sub[0, 2] == 0


def test_subsection_depth_extract_empty_rectangle():
    # Given
    color_arr: npt.NDArray[np.uint8] = np.ones(shape=(3, 3), dtype=np.uint8)
    depth_arr: npt.NDArray[np.uint16] = np.ones(shape=(3, 3), dtype=np.uint16)
    depth_arr[1, 1] = 0
    f1 = FS1(color_arr, depth_arr, T(1), "intrinsics")

    # When
    sub = f1.subsection_depth(Rectangle(1, 1, 1, 1))

    # Then
    assert sub.shape == (0, 0)


def test__subsection_depth_extract_top_left_pixel():
    # Given
    color_arr: npt.NDArray[np.uint8] = np.ones(shape=(3, 3), dtype=np.uint8)
    depth_arr: npt.NDArray[np.uint16] = np.ones(shape=(3, 3), dtype=np.uint16)
    depth_arr[0, 0] = 0
    f1 = FS1(color_arr, depth_arr, T(1), "intrinsics")

    # When
    sub = f1.subsection_depth(Rectangle(0, 0, 1, 1))

    # Then
    assert sub.shape == (1, 1)
    assert sub[0, 0] == 0


def test__subsection_depth_out_of_bounds_lt_x():
    # Given
    color_arr: npt.NDArray[np.uint8] = np.ones(shape=(3, 3), dtype=np.uint8)
    depth_arr: npt.NDArray[np.uint16] = np.ones(shape=(3, 3), dtype=np.uint16)
    depth_arr[1, 1] = 0
    f1 = FS1(color_arr, depth_arr, T(1), "intrinsics")

    # When
    with pytest.raises(IndexError) as exception:
        _ = f1.subsection_depth(Rectangle(-1, 0, 2, 2))

    # Then
    assert str(exception.value) == "Expected non-negative x0, got -1"


def test__subsection_depth_out_of_bounds_gt_x():
    # Given
    color_arr: npt.NDArray[np.uint8] = np.ones(shape=(3, 3), dtype=np.uint8)
    depth_arr: npt.NDArray[np.uint16] = np.ones(shape=(3, 3), dtype=np.uint16)
    depth_arr[1, 1] = 0
    f1 = FS1(color_arr, depth_arr, T(1), "intrinsics")

    # When
    with pytest.raises(IndexError) as exception:
        _ = f1.subsection_depth(Rectangle(0, 0, 5, 2))

    # Then
    assert str(exception.value) == "Expected x1 less/equal than 3, got 5"


def test__subsection_depth_out_of_bounds_lt_y():
    # Given
    color_arr: npt.NDArray[np.uint8] = np.ones(shape=(3, 3), dtype=np.uint8)
    depth_arr: npt.NDArray[np.uint16] = np.ones(shape=(3, 3), dtype=np.uint16)
    depth_arr[1, 1] = 0
    f1 = FS1(color_arr, depth_arr, T(1), "intrinsics")

    # When
    with pytest.raises(IndexError) as exception:
        _ = f1.subsection_depth(Rectangle(0, -1, 2, 2))

    # Then
    assert str(exception.value) == "Expected non-negative y0, got -1"


def test__subsection_depth_out_of_bounds_gt_y():
    # Given
    color_arr: npt.NDArray[np.uint8] = np.ones(shape=(3, 3), dtype=np.uint8)
    depth_arr: npt.NDArray[np.uint16] = np.ones(shape=(3, 3), dtype=np.uint16)
    depth_arr[1, 1] = 0
    f1 = FS1(color_arr, depth_arr, T(1), "intrinsics")

    # When
    with pytest.raises(IndexError) as exception:
        _ = f1.subsection_depth(Rectangle(0, 0, 2, 5))

    # Then
    assert str(exception.value) == "Expected y1 less/equal than 3, got 5"


def test__subsection_depth_extract_center_pixel():
    # Given
    color_arr: npt.NDArray[np.uint8] = np.ones(shape=(3, 3), dtype=np.uint8)
    depth_arr: npt.NDArray[np.uint16] = np.ones(shape=(3, 3), dtype=np.uint16)
    depth_arr[1, 1] = 0
    f1 = FS1(color_arr, depth_arr, T(1), "intrinsics")

    # When
    sub = f1.subsection_depth(Rectangle(1, 1, 2, 2))

    # Then
    assert sub.shape == (1, 1)
    assert sub[0, 0] == 0


def test__subsection_depth_extract_center_row():
    # Given
    color_arr: npt.NDArray[np.uint8] = np.ones(shape=(3, 3), dtype=np.uint8)
    depth_arr: npt.NDArray[np.uint16] = np.ones(shape=(3, 3), dtype=np.uint16)
    depth_arr[1, :] = 0
    f1 = FS1(color_arr, depth_arr, T(1), "intrinsics")

    # When
    sub = f1.subsection_depth(Rectangle(0, 1, 3, 2))

    # Then
    assert sub.shape == (1, 3)
    assert sub[0, 0] == 0 and sub[0, 1] == 0 and sub[0, 2] == 0


def test__different_frames_with_same_time():
    # Given
    color_arr: npt.NDArray[np.uint8] = np.ones(shape=(3, 3), dtype=np.uint8)
    depth_arr: npt.NDArray[np.uint16] = np.ones(shape=(3, 3), dtype=np.uint16)

    f1_0 = FS1(color_arr, depth_arr, T(1), "intrinsics")
    f1_1 = FS1(color_arr, depth_arr, T(1), "intrinsics")

    # Then
    assert f1_0.time == f1_1.time
