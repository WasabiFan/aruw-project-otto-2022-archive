"""Data class to represent a target, with a bounding rectangle and color."""
from abc import ABC
from dataclasses import dataclass

from project_otto.geometry import Rectangle
from project_otto.robomaster import TeamColor


@dataclass(frozen=True)
class DetectedTargetRegion(ABC):
    """
    Represents an individual target, such as a single plate or robot.

    Contains the :class:`~project_otto.robomaster.TeamColor` of the target and the
    :class:`~project_otto.geometry.Rectangle` bounding it.
    """

    color: TeamColor
    rectangle: Rectangle[float]


@dataclass(frozen=True)
class DetectedPlateRegion(DetectedTargetRegion):
    """
    An individual robot plate.
    """

    pass
