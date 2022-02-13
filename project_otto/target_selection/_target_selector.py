import logging
from typing import List, Optional

from project_otto.target_selection._target_selector_config import TargetSelectorConfig
from project_otto.target_tracker import TrackedTarget


class TargetSelector:
    """
    Selects the best target from a list of targets for a given set of rules and weights.

    Args:
        config: a TargetSelectorConfig specifying the rules and weights to use.
    """

    def __init__(self, config: TargetSelectorConfig):
        self._config = config
        self._selected_target: Optional[TrackedTarget] = None

    @property
    def selected_target(self):
        """
        Returns the target returned the last time select_target was run.
        """
        return self._selected_target

    def select_target(self, targets: List[TrackedTarget]) -> Optional[TrackedTarget]:
        """
        Finds the best target from a list of targets.

        The best target has the lowest weighted sum of scores for the target selection rules
        specified by the configuration. Returns None if none of the given targets are valid.

        Args:
            targets: List of targets to evaluate
        Returns:
            The target with the lowest evaluation score, None if no target is valid.
        """
        target_scores = list(map(lambda target: (target, self._evaluate_target(target)), targets))
        valid_targets = [
            (target, score)
            for target, score in target_scores
            if score is not None
            and (
                self._config.maximum_score_threshold is None
                or score < self._config.maximum_score_threshold
            )
        ]

        if len(valid_targets) == 0:
            return None

        min_target, _ = min(valid_targets, key=lambda target_score: target_score[1])
        self._selected_target = min_target
        return min_target

    def _evaluate_target(self, target: TrackedTarget) -> Optional[float]:
        """
        Evaluates the score and validity of a given target, lower scores being preferable.

        Calculates the weighted sum of scores for the given target using rules from the config.
        If the target is marked as invalid by any of the rules, then it is invalid.

        Args:
            target: Target to evaluate

        Returns:
            Weighted sum of scores using the rules and weights from the config, or None
            if the target is invalid.
        """
        weighted_score = 0
        for rule, weight in self._config.rule_weights:
            rule_score = rule.get_score(target)
            if rule_score is None:
                logging.info("Dropped invalid target")
                return None
            weighted_score += weight * rule_score
        return weighted_score
