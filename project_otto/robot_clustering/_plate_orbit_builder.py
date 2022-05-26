import math
from dataclasses import dataclass
from typing import Generic, TypeVar

from project_otto.frames import Frame
from project_otto.spatial import Position, Vector

from ._observer_state import ObserverState
from ._plate_orbit import PlateOrbit

OrbitFrame = TypeVar("OrbitFrame", bound="Frame")


@dataclass
class PlateOrbitBuilder(Generic[OrbitFrame]):
    """Factory to assist in plate orbit construction."""

    observer_state: ObserverState[OrbitFrame]
    radius_prior: float

    def from_one_plate(self, plate: Position[OrbitFrame]) -> PlateOrbit[OrbitFrame]:
        """Returns: a plate orbit estimate given one plate position."""
        relative = plate - self.observer_state.position
        projected_relative = Vector[OrbitFrame].from_values([relative.x, relative.y, 0.0])
        predicted_center = plate + self.radius_prior * projected_relative.unit()
        return PlateOrbit(predicted_center, self.radius_prior)

    def from_two_plates(
        self, a: Position[OrbitFrame], b: Position[OrbitFrame]
    ) -> PlateOrbit[OrbitFrame]:
        """Returns: a plate orbit estimate given two plate positions."""
        midpoint = Position.mean(a, b)
        x, y, _ = (b - a).as_tuple()
        delta = Vector.from_values([-y, x, 0.0]) / 2.0
        predicted_center = max(
            (midpoint + delta, midpoint - delta),
            key=lambda x: Position.distance(self.observer_state.position, x),
        )
        predicted_radius = math.sqrt(x * x + y * y) / math.sqrt(2.0)
        return PlateOrbit(predicted_center, predicted_radius)
