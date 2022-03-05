from typing import Any, Tuple

import numpy as np
import numpy.typing as npt
from cv2 import LINE_8, circle, rectangle  # type: ignore

from project_otto.geometry import Point, Rectangle


def draw_point(
    image: npt.NDArray[np.uint8],
    point: Point[Any],
    color: Tuple[int, int, int],
    radius: float = 3,
    thickness: int = 3,
    linetype: int = LINE_8,
):
    """
    Draws a point on an image.

    Args:
        image: the image as a uint8 numpy array
        point: the Point to draw
        radius: the size of the point
        color: a BGR tuple color
        thickness: the thickness of the point
    """
    circle(image, (point.x, point.y), radius, color, thickness, linetype)


def draw_rectangle(
    image: npt.NDArray[np.uint8],
    rect: Rectangle[Any],
    color: Tuple[int, int, int] = (0, 0, 0),
    thickness: int = 3,
    linetype: int = LINE_8,
):
    """
    Draws a rectangle on an image.

    Args:
        image: the image as a uint8 numpy array
        point: the Rectangle to draw
        color: a BGR tuple color
        thickness: the thickness of the rectangle
    """
    rectangle(
        image, (rect.x0, rect.y0), (round(rect.x1), round(rect.y1)), color, thickness, linetype
    )
