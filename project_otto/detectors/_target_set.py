"""Target Containers."""
from dataclasses import dataclass
from typing import Set

from project_otto.geometry import Rectangle
from project_otto.robomaster import TeamColor


@dataclass
class Target:
    """
    Represents an individual target, such as a single plate or robot.

    Contains the :class:`~project_otto.robomaster.TeamColor` of the target and the
    :class:`~project_otto.geometry.Rectangle` bounding it.
    """

    color: TeamColor
    rectangle: Rectangle[float]


@dataclass
class ImageDetectedTargetSet:
    """
    Represents a set of detected targets.
    """

    plates: Set[Target]

    def add_target(self, target: Target) -> None:
        """
        Adds a :class:`Target` to the set of detected targets.

        Args:
            target: The :class:`Target` to be added
        """
        self.plates.add(target)
