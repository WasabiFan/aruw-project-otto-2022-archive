"""Target selection rules."""
from ._config import TargetSelectorConfiguration, TurretAngleLimitsConfiguration
from ._fire_rate import FireRate
from ._in_range import in_pitch_range, in_yaw_range
from ._scored_target import ScoredTarget
from ._select_target import select_target
from ._target_selection_rules import (
    IdentityRule,
    TargetSelectionRule,
    TurretAngleLimitsRule,
    TurretDistanceRule,
    TurretRotationDifferenceRule,
)
from ._target_selector import TargetSelector
from ._target_selector_update_state import TargetSelectorUpdateState

__all__ = [
    "TurretAngleLimitsRule",
    "TurretDistanceRule",
    "TurretRotationDifferenceRule",
    "select_target",
    "in_yaw_range",
    "in_pitch_range",
    "TargetSelector",
    "TargetSelectionRule",
    "TargetSelectorUpdateState",
    "IdentityRule",
    "TargetSelectorConfiguration",
    "TurretAngleLimitsConfiguration",
    "ScoredTarget",
    "FireRate",
]
