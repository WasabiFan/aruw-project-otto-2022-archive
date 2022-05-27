from enum import Enum


class FireRate(Enum):
    """The fire rate intensity at which to shoot a target with."""

    ZERO = 0
    LOW = 1
    MEDIUM = 2
    HIGH = 3

    @classmethod
    def score_to_fire_rate(cls, score: float, threshold_score: float) -> "FireRate":
        """
        Computes the fire rate associated with the score that is passed in.

        Args:
            score: the score of the target.
            maximum_score: the maximum score a target can have.

        Returns:
            The fire rate. Returns the maximum fire rate if a maximum score has not been
            specified.
        """
        if 0 <= score <= threshold_score / 3:
            return FireRate.HIGH
        elif threshold_score / 3 < score <= 2 * (threshold_score / 3):
            return FireRate.MEDIUM
        else:
            return FireRate.LOW
