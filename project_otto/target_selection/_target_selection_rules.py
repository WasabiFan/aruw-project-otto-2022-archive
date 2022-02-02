import math
from abc import ABC, abstractclassmethod
from typing import Optional

from project_otto.frames import TurretFrame, WorldFrame
from project_otto.spatial import Orientation, Position, Transform
from project_otto.target_tracker import TrackedTarget


class TargetSelectionRule(ABC):
    """
    Abstract class for target selection rules.
    """

    @abstractclassmethod
    def get_score(self, target: TrackedTarget) -> Optional[float]:
        """
        Compute the target score for aiming based on the rules, ranging from 0 to 100.

        Higher scores indicate less desirability to shoot at. None will be returned to disqualify
        a target from being aimed at.

        Args:
            A target in WorldFrame to evaluate.
        Returns:
            The score of the target based on selected rules, None if target should be invalid.
        """
        pass


class PositionBasedRule(TargetSelectionRule):
    """
    Base class for rules based on target's position in turret frame.
    """

    def _get_world_to_turret_transform(self) -> Transform[WorldFrame, TurretFrame]:
        """
        Returns Transform from WorldFrame to TurretFrame.

        Returns:
            A Transform from WorldFrame to TurretFrame.
        """
        return Transform(Position(0, 0, 0), Orientation(1, 0, 0, 0), WorldFrame, TurretFrame)

    def _get_distance(self, position: Position[TurretFrame]) -> float:
        """
        Calculates the distance from the origin to a position in the turret's frame.

        Args:
            A position in the turret's frame

        Returns:
            The distance from the position to the turret in the turret's frame.
        """
        return math.sqrt(position.x ** 2 + position.y ** 2 + position.z ** 2)


class TurretRotationDifferenceRule(PositionBasedRule):
    """
    Rule based on rotational distance between target and the turret.
    """

    def get_score(self, target: TrackedTarget) -> Optional[float]:
        """
        Calculate the aiming score of the given target.

        The aiming score represents how much the turret would have to rotate to aim at the target.
        In the worst case, the score returned would be 100, which means the turret would have to
        rotate 180 degrees to aim at the target.

        Args:
            target_in_world_frame: A target object in the WorldFrame to evaluate.

        Returns:
            A float value that ranges from 0 to 100. The higher the value is, the worse the target
            is.
        """
        transform = self._get_world_to_turret_transform()
        position = transform.apply_to_position(target.latest_estimated_position)
        if position.x == 0 and position.y == 0 and position.z == 0:
            return 0
        target_angle_score_from_turret_center = (
            math.acos(position.x / self._get_distance(position)) * 100 / math.pi
        )
        return target_angle_score_from_turret_center


class TurretDistanceRule(PositionBasedRule):
    """
    Rule based on distance between target and turret.

    Args:
        max_distance: Maximum distance beyond which targets are not considered.
    """

    def __init__(self, max_distance: int):
        self._max_distance = max_distance

    def get_score(self, target: TrackedTarget) -> Optional[float]:
        """
        Calculate the distance score of the given target.

        The distance score represents how difficult the target
        is to aim at based on the distance from the target to the turret.
        If the target is more than MAX_DISTANCE meters from turret, None will be returned
        representing the target is invalid.

        Arg:
        Args:
            target_in_world_frame: A target object in the WorldFrame to evaluate.

        Returns:
            A float value that ranges from 0 to 100. The higher the value is, the worse the target
            is. None if the target is invalid.
        """
        transform = self._get_world_to_turret_transform()
        position = transform.apply_to_position(target.latest_estimated_position)
        score: float = self._get_distance(position) * (100 / self._max_distance)
        if score > 100:
            return None
        return score
