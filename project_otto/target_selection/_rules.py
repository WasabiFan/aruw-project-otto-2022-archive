import math
from abc import ABC, abstractclassmethod
from typing import Generic, Optional, TypeVar

from project_otto.frames import TurretFrame, WorldFrame
from project_otto.spatial import Frame, Orientation, Position, Transform, Vector

MAX_DISTANCE: int = 5
F = TypeVar("F", bound="Frame")


class Target(Generic[F]):
    """
    A class that represents a target detected by the camera, for rules class test only.

    The unit used in this class is meters. Target assumed to be
    in turret frame.

    Args:
        position: The position of target in the turret frame.
        velocity: The velocity of target in the turret frame.
        acceleration: The acceleration of target in the turret frame.
    """

    def __init__(
        self,
        position: Position[F],
        velocity: Vector[F],
        acceleration: Vector[F],
    ):

        self.position = position
        self.velocity = velocity
        self.acceleration = acceleration

    def __eq__(self, other_target: "Target[F]") -> bool:
        """
        Check if two targets have equal position, velocity, and acceleration.

        Returns:
            True if they are equal, else False.

        """
        return (
            self.position == other_target.position
            and self.velocity == other_target.velocity
            and self.acceleration == other_target.acceleration
        )


class Rule(ABC):
    """
    A abstract class for target selection rules.
    """

    @abstractclassmethod
    def get_score(self, target_in_world_frame: "Target[WorldFrame]") -> Optional[float]:
        """
        Compute the target score for aimming based on the rules. The score will range from 0 to 100.

        The higher the score is, the less worth it is to aim the target. None will be returned if
        the target is invalid, which means the target shouldn't be aimmed.

        Args:
            A target object in WorldFrame to evaluate.
        Returns:
            The score of the target based on selected rules.
        """
        ...

    def _get_distance(self, target: "Target[TurretFrame]") -> float:
        """
        Calcualte the distance from turret to the target in TurretFrame.

        Args:
            A target in TurretFrame

        Returns:
            A float value that represents the distance from given target to turret in TurretFrame.
        """
        return math.sqrt(target.position.x ** 2 + target.position.y ** 2 + target.position.z ** 2)

    def _frame_transform(self, target: "Target[WorldFrame]") -> Target[TurretFrame]:
        """
        A private method to transform the given Target in WorldFrame to a Target in TurretFrame.

        Args:
            A Target in WorldFrame.

        Returns:
            A Target in TurretFrame transformed from the given Target in WorldFrame.
        """
        # Temporarily defined Transform for test, which does not do any value transform
        transform_provider = Transform(
            Position(0, 0, 0), Orientation(1, 0, 0, 0), WorldFrame, TurretFrame
        )
        return Target(
            transform_provider.apply_to_position(target.position),
            transform_provider.apply_to_vector(target.velocity),
            transform_provider.apply_to_vector(target.acceleration),
        )


class NearExistingAimLocationRule(Rule):
    """
    The turret rotation rule class.
    """

    def get_score(self, target_in_world_frame: "Target[WorldFrame]") -> Optional[float]:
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
        target: Target[TurretFrame] = self._frame_transform(target_in_world_frame)
        if target.position.x == 0 and target.position.y == 0 and target.position.z == 0:
            return 0
        target_angle_score_from_turret_center = (
            math.acos(target.position.x / self._get_distance(target)) * 100 / math.pi
        )
        return target_angle_score_from_turret_center


class DistanceRule(Rule):
    """
    The target distance rule class.
    """

    def get_score(self, target_in_world_frame: "Target[WorldFrame]") -> Optional[float]:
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
        target: Target[TurretFrame] = self._frame_transform(target_in_world_frame)
        score: float = self._get_distance(target) * (100 / MAX_DISTANCE)
        if score > 100:
            return None
        return score
