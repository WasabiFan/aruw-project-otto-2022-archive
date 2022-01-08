from dataclasses import dataclass
from typing import List, Tuple

from ._target_selection_rules import TargetSelectionRule


@dataclass
class TargetSelectorConfig:
    """
    Configuration for how targets should be evaluated and selected.

    TargetSelectorConfig contains a collection of weighted rules which are aggregated
    to determine a target's score.

    Args:
        rule_weights: A dictionary of target selection rule to corresponding weight
    """

    rule_weights: List[Tuple[TargetSelectionRule, float]]
