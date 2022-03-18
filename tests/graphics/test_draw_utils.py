import numpy as np
import numpy.typing as npt

from project_otto.geometry import IntPoint, IntRectangle
from project_otto.graphics import COLORS, draw_point, draw_rectangle


def test__draw_point__small_point_draws_in_middle():
    # Given
    img: npt.NDArray[np.uint8] = np.ones(shape=(5, 5), dtype=np.uint8)
    p: IntPoint = IntPoint(2, 2)
    ans: npt.NDArray[np.uint8] = np.array(
        [[1, 1, 1, 1, 1], [1, 1, 0, 1, 1], [1, 0, 1, 0, 1], [1, 1, 0, 1, 1], [1, 1, 1, 1, 1]]
    )

    # When
    draw_point(img, p, 1, COLORS.BLACK, 1)

    # Then
    np.testing.assert_array_almost_equal(img, ans)


def test__draw_point__large_point_draws_in_middle():
    # Given
    img: npt.NDArray[np.uint8] = np.ones(shape=(7, 7), dtype=np.uint8)
    p: IntPoint = IntPoint(3, 3)
    ans: npt.NDArray[np.uint8] = np.array(
        [
            [1, 1, 1, 1, 1, 1, 1],
            [1, 1, 1, 0, 1, 1, 1],
            [1, 1, 0, 1, 0, 1, 1],
            [1, 0, 1, 1, 1, 0, 1],
            [1, 1, 0, 1, 0, 1, 1],
            [1, 1, 1, 0, 1, 1, 1],
            [1, 1, 1, 1, 1, 1, 1],
        ]
    )

    # When
    draw_point(img, p, 2, COLORS.BLACK, 1)

    # Then
    np.testing.assert_array_almost_equal(img, ans, verbose=True)


def test__draw_rectangle__rectangle_draws_in_middle():
    # Given
    img: npt.NDArray[np.uint8] = np.ones(shape=(5, 5), dtype=np.uint8)
    p: IntRectangle = IntRectangle(0, 1, 4, 3)
    ans: npt.NDArray[np.uint8] = np.array(
        [[1, 1, 1, 1, 1], [0, 0, 0, 0, 0], [0, 1, 1, 1, 0], [0, 0, 0, 0, 0], [1, 1, 1, 1, 1]]
    )
    # When
    draw_rectangle(img, p, COLORS.BLACK, 1)

    # Then
    np.testing.assert_array_almost_equal(img, ans, verbose=True)


def test__draw_point__point_draws_offscreen():
    # Given
    img: npt.NDArray[np.uint8] = np.ones(shape=(5, 5), dtype=np.uint8)
    p: IntPoint = IntPoint(2, 2)
    ans: npt.NDArray[np.uint8] = np.array(
        [[0, 0, 1, 0, 0], [0, 1, 1, 1, 0], [1, 1, 1, 1, 1], [0, 1, 1, 1, 0], [0, 0, 1, 0, 0]]
    )

    # When
    draw_point(img, p, 3, COLORS.BLACK, 1)

    # Then
    np.testing.assert_array_almost_equal(img, ans)


def test__draw_rectangle__rectangle_draws_offscreen():
    # Given
    img: npt.NDArray[np.uint8] = np.ones(shape=(5, 5), dtype=np.uint8)
    p: IntRectangle = IntRectangle(1, 1, 6, 3)
    ans: npt.NDArray[np.uint8] = np.array(
        [[1, 1, 1, 1, 1], [1, 0, 0, 0, 0], [1, 0, 1, 1, 1], [1, 0, 0, 0, 0], [1, 1, 1, 1, 1]]
    )
    # When
    draw_rectangle(img, p, COLORS.BLACK, 1)

    # Then
    np.testing.assert_array_almost_equal(img, ans, verbose=True)
