from typing import Generic, List, MutableSet, TypeVar

from project_otto.robomaster import TeamColor
from project_otto.spatial import Frame, Position
from project_otto.target_detector import DetectedTargetPosition

InFrame = TypeVar("InFrame", bound="Frame")


class TargetGrouper(Generic[InFrame]):
    """
    Represents target grouping configuration for the purpose of center estimation.

    Centers are estimated by way of pairing targets further from eachother than min_radius
    and closer to eachother than max_radius and, subsequently, mapping target pairs to their
    respective means.

    Args:
        min_radius: the minimum distance allowed between paired plates.
        max_radius: the maximum distance allowed between paired plates.
        enemy_color: the team color of the opponent. Only targets of enemy_color are considered.
    """

    _min_radius: float
    _max_radius: float
    _enemy_color: TeamColor

    def __init__(self, min_radius: float, max_radius: float, enemy_color: TeamColor):
        self._min_radius = min_radius
        self._max_radius = max_radius
        self._enemy_color = enemy_color

    def _satisfactory(self, a: Position[InFrame], b: Position[InFrame]) -> bool:
        return self._min_radius <= Position.distance(a, b) <= self._max_radius

    def _retrieve_center_estimate(
        self,
        target: DetectedTargetPosition[InFrame],
        targets_set: MutableSet[DetectedTargetPosition[InFrame]],
    ) -> Position[InFrame]:
        satisfying_targets = [
            x for x in targets_set if self._satisfactory(target.position, x.position)
        ]

        if satisfying_targets:
            best = min(
                satisfying_targets,
                key=lambda x: Position.distance(target.position, x.position),
            )
            targets_set.remove(best)
        else:
            best = None

        return (
            Position.mean(target.position, best.position) if best is not None else target.position
        )

    def group_targets(
        self, targets: List[DetectedTargetPosition[InFrame]]
    ) -> List[Position[InFrame]]:
        """
        Converts the provided target list to a list of positions corresponding to center estimates.

        Iteratively computes a center estimate for each unpaired target remaining in the passed
        targets list. Targets are greedily paired with satisfying unpaired targets at each step. If
        a satisfactory pairing is found, the mean of the pair is appended to the returned list and
        both targets are no longer considered in future pairings. If no satisfactory pairing exists
        for a target, only the target's position is appended to the returned list.

        Args:
            targets: a list of observed targets.
        """
        targets = [target for target in targets if target.color == self._enemy_color]
        targets_set: MutableSet[DetectedTargetPosition[InFrame]] = set(targets)
        center_estimates: List[Position[InFrame]] = []

        for target in targets:
            if target in targets_set:
                targets_set.remove(target)
                center_estimates.append(self._retrieve_center_estimate(target, targets_set))

        return center_estimates
