from dataclasses import dataclass
from typing import Generic, TypeVar

from project_otto.target_tracker import TrackedTarget

from ._fire_rate import FireRate

InTrackedTarget = TypeVar("InTrackedTarget", bound=TrackedTarget)


@dataclass
class ScoredTarget(Generic[InTrackedTarget]):
    """
    Holds a target and its associated score.
    """

    target: InTrackedTarget
    score: float

    def fire_rate(self, threshold_score: float) -> FireRate:
        """
        Returns the fire rate of the scored target.

        Args:
            maximum_score: the maximum score that a target can have.
        """
        return FireRate.score_to_fire_rate(self.score, threshold_score)
