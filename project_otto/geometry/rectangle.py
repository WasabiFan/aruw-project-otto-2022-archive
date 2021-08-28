"""A Generic 2D Rectangle."""
from dataclasses import dataclass
from typing import Generic, TypeVar

from project_otto.geometry.point import Point

T = TypeVar("T", int, float)


@dataclass
class Rectangle(Generic[T]):
    """
    A 2D rectangle, represented as the top-left ``(x0, y0)`` and bottom-right ``(x1, y1)`` points.
    """

    x0: T
    y0: T
    x1: T
    y1: T

    @classmethod
    def from_point(cls, top_left: Point[T], width: T, height: T):
        """Convert the provided top left vertex and width and height values to a rectangle."""
        return cls(top_left.x, top_left.y, top_left.x + width, top_left.y + height)

    def center(self) -> Point[T]:
        """Return a point corresponding to the center of the rectangle."""
        return Point[T]((self.x0 + self.x1) / 2, (self.y0 + self.y1) / 2)

    def top_left(self) -> Point[T]:
        """Return a point corresponding to the top left vertex of the rectangle."""
        return Point[T](self.x0, self.y0)

    def bottom_right(self) -> Point[T]:
        """Return a point corresponding to the bottom right vertex of the rectangle."""
        return Point[T](self.x1, self.y1)

    def width(self) -> T:
        """Return the width of the rectangle."""
        return self.x1 - self.x0

    def height(self) -> T:
        """Return the height of the rectangle."""
        return self.y1 - self.y0


FloatRectangle = Rectangle[float]
IntRectangle = Rectangle[int]
