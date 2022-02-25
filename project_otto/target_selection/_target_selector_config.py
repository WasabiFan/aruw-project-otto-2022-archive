from dataclasses import dataclass
from typing import Optional


@dataclass
class TargetSelectorConfig:
    """
    Configuration for how targets should be evaluated and selected.

    Args:
        maximum_score_threshold: A maximum score threshold for selecting valid targets
    """

    maximum_score_threshold: Optional[float]
