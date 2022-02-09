from typing import Generic, List, MutableSet, TypeVar

from project_otto.spatial import Frame, Position

from ._position_moving_average import PositionMovingAverage

InFrame = TypeVar("InFrame", bound="Frame")


class VariableKMeans(Generic[InFrame]):
    """
    Represents a varying number of tracked centers in a three-dimensional space as moving averages.

    Each tracked center is represented as a moving average which is updated on each call to the
    update method. New center estimates are assigned to existing moving averages greedily. The
    cardinality of the set of tracked centers grows on calls to the update method for which there
    exist new center estimates that cannot be assigned to an existing tracked center moving average.
    The cardinality of the set of tracked centers decreases when the age of any of the tracked
    center moving average exceeds the specified age_limit following a call to update. The centers
    estimated by each moving average can be queried by way of the centers method.

    Args:
        age_limit: specifies the age at which moving averages are culled.
        max_window_length: maximum length of the sliding windows the moving averages corresponding
            to tracked centers are averaged over.
        max_radius: specifies the maximum radius for which a new center estimate can be
            associated with an existing tracked center.
    """

    _age_limit: int
    _max_window_length: int
    _max_radius: float
    _tracked_centers: List[PositionMovingAverage[InFrame]]

    def __init__(self, age_limit: int, max_window_length: int, max_radius: float):
        self._age_limit = age_limit
        self._max_window_length = max_window_length
        self._max_radius = max_radius
        self._tracked_centers = []

    @property
    def num_tracked_centers(self):
        """
        Returns: the cardinality of the set of currently tracked centers.
        """
        return len(self._tracked_centers)

    def centers(self):
        """
        Returns: the current tracked center estimates.
        """
        return [x.mean for x in self._tracked_centers]

    def update(self, observed_target_positions: List[Position[InFrame]]):
        """
        Updates the tracked centers using the provided new center position estimates.

        Each center estimate is assigned greedily to one of the tracked center moving
        averages provided there exists an unassigned tracked center within _max_radius of the
        given new center estimate. New tracked centers moving averages are created for unassigned
        new center estimates and unassigned tracked center moving averages are aged. Finally,
        tracked center moving averages greater than equal to the _age_limit are culled.

        Args:
            observed_target_positions: a list of new center estimates for the current time step.
        """
        new_centers: List[PositionMovingAverage[InFrame]] = []
        available_centers: MutableSet[PositionMovingAverage[InFrame]] = set(self._tracked_centers)

        for position in observed_target_positions:

            best_center = min(
                available_centers, default=None, key=lambda x: Position.distance(x.mean, position)
            )

            if (
                best_center is None
                or Position.distance(best_center.mean, position) > self._max_radius
            ):
                new_centers.append(PositionMovingAverage(position, self._max_window_length))
            else:
                available_centers.remove(best_center)
                best_center.update(position)

        for center in available_centers:
            center.update()

        self._tracked_centers = [
            x for x in self._tracked_centers if x.age < self._age_limit
        ] + new_centers
