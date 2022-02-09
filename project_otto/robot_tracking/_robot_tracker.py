from typing import List

from project_otto.frames import WorldFrame
from project_otto.spatial import Position
from project_otto.target_detector import DetectedTargetPosition

from ._target_grouper import TargetGrouper
from ._variable_k_means import VariableKMeans


class RobotTracker:
    """
    Represents the robot tracker state.

    Args:
        target_grouper: the target matcher to use for target pairing and center estimation.
        variable_k_means: the tracked centers.
    """

    _target_grouper: TargetGrouper[WorldFrame]
    _variable_k_means: VariableKMeans[WorldFrame]

    def __init__(
        self,
        target_grouper: TargetGrouper[WorldFrame],
        variable_k_means: VariableKMeans[WorldFrame],
    ):
        self._target_grouper = target_grouper
        self._variable_k_means = variable_k_means

    def update(self, targets: List[DetectedTargetPosition[WorldFrame]]):
        """
        Updates the tracked center estimates using the passed target list.

        Args:
            targets: a list of observed targets.
        """
        grouped_target_positions = self._target_grouper.group_targets(targets)
        self._variable_k_means.update(grouped_target_positions)

    @property
    def centers(self) -> List[Position[WorldFrame]]:
        """
        Returns: the current tracked center estimates.
        """
        return self._variable_k_means.centers()
