from dataclasses import dataclass

from project_otto.time import Duration


@dataclass
class RobotTrackerConfig:
    """Configuration for a :class:`RobotTracker`."""

    min_radius: float
    max_radius: float
    age_limit: Duration
    interpolation_coefficient: float
