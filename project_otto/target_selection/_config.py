from dataclasses import dataclass
from typing import Optional


@dataclass
class TargetSelectorConfiguration:
    """
    Configuration for how targets should be evaluated and selected.

    Args:
        maximum_score_threshold: A maximum score threshold for selecting valid targets
        max_radius: The maximum radius for which a plate is associated with a robot
    """

    maximum_score_threshold: Optional[float]
    fire_rate_score_threshold: float
    max_radius: float


@dataclass
class SentryBaseRejectionConfiguration:
    """
    Configuration for Base Rejection on sentry. Includes rail and odom offsets.

        Args:
        base_plate_height_min: Meters from ground that plate must be centered above to be rejected
        base_plate_height_max: Meters from ground that plate must be centered below to be rejected
        rail_height: Meters from ground to bottom of sentry rail
        odom_to_rail_height: Meters from odometry reference point to bottom of rail
    """

    base_plate_height_min: float
    base_plate_height_max: float
    rail_height: float
    odom_to_rail_height: float


@dataclass
class TurretAngleLimitsConfiguration:
    """
    Configuration for turret angle limits. Includes allowed pitch and yaw angles.

    Values must be wrapped [0,360). Pitch values must be in range [0, 90] U [270, 360), AKA "not
    backwards." If a pitch angle is "backwards" from straight ahead, 1) it doesn't work with
    `hypot()` used in `in_pitch_range`, and 2) it really doesn't make logical sense.

    Also note that angle "0" corresponds to straight ahead, which is aligned with the
    chassis-relative turret base frame. Range should follow the right-hand rule.

    Args:
        min_yaw: float representing the minimum allowed rotation angle, in degrees.
        max_yaw: float representing the maximum allowed rotation angle, in degrees.
        min_pitch: float representing the minimum allowed pitch angle, in degrees.
        max_pitch: float representing the maximum allowed pitch angle, in degrees.
    """

    min_yaw: Optional[float]
    max_yaw: Optional[float]
    min_pitch: Optional[float]
    max_pitch: Optional[float]

    def __post_init__(self):
        """post-init hook for the @dataclass's generated __init__ function."""
        if self.min_yaw is not None and not (0 <= self.min_yaw < 360):
            raise ValueError(f"min_yaw should be in range [0, 360), got {self.min_yaw}")
        if self.max_yaw is not None and not (0 <= self.max_yaw < 360):
            raise ValueError(f"max_yaw should be in range [0, 360), got {self.max_yaw}")
        if self.min_pitch is not None and not (
            0 <= self.min_pitch <= 90 or 270 <= self.min_pitch < 360
        ):
            raise ValueError(
                f"min_pitch should be in range [0, 90] U [270, 360), got {self.min_pitch}"
            )
        if self.max_pitch is not None and not (
            0 <= self.max_pitch <= 90 or 270 <= self.max_pitch < 360
        ):
            raise ValueError(
                f"max_pitch should be in range [0, 90] U [270, 360), got {self.max_pitch}"
            )
