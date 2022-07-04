from dataclasses import dataclass
from typing import Generic, Tuple, TypeVar

from project_otto.filters import float_interpolation_function
from project_otto.frames import Frame
from project_otto.spatial import Position

OrbitFrame = TypeVar("OrbitFrame", bound="Frame")


@dataclass(frozen=True)
class PlateOrbit(Generic[OrbitFrame]):
    """Represents a z axis normal orbit in the specified circle frame and of fixed radius."""

    center: Position[OrbitFrame]
    radius: float

    def nearest(self, position: Position[OrbitFrame]) -> Position[OrbitFrame]:
        """Returns: the nearest point on the circumference of the orbit to the position."""
        projection = Position[OrbitFrame].from_values([position.x, position.y, self.center.z])
        delta = projection - self.center
        return self.center + self.radius * delta.unit()

    @classmethod
    def interpolate(
        cls,
        alpha: float,
        xs: Tuple["PlateOrbit[OrbitFrame]", "PlateOrbit[OrbitFrame]"],
        drag_radius_scale: float = 1.0,
    ) -> "PlateOrbit[OrbitFrame]":
        """Returns: the orbit obtained by linearly interpolating between the two orbits."""
        x0, x1 = xs
        raw_position = Position.interpolate(alpha, (x0.center, x1.center))
        dragged_position = (
            x1.center + drag_radius_scale * x0.radius * (raw_position - x1.center).unit()
        )
        corrected_position = min(
            [raw_position, dragged_position], key=lambda x: Position.distance(x1.center, x)
        )
        return cls(
            corrected_position,
            float_interpolation_function(alpha, (x0.radius, x1.radius)),
        )

    @staticmethod
    def distance(a: "PlateOrbit[OrbitFrame]", b: "PlateOrbit[OrbitFrame]") -> float:
        """Returns: the distance between the orbits' centers."""
        return Position.distance(a.center, b.center)
