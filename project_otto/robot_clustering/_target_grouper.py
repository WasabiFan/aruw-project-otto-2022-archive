from typing import Generic, List, MutableSet, Tuple, TypeVar

from project_otto.frames import WorldFrame
from project_otto.spatial import Position
from project_otto.target_tracker import TrackedTarget

from ._observer_state import ObserverState
from ._plate_orbit_builder import PlateOrbitBuilder
from ._timestamped_plate_orbit import TimestampedPlateOrbit

InTrackedTarget = TypeVar("InTrackedTarget", bound="TrackedTarget")


class TargetGrouper(Generic[InTrackedTarget]):
    """
    Represents target grouping configuration for the purpose of center estimation.

    Centers are estimated by way of pairing targets further from eachother than min_radius
    and closer to eachother than max_radius and, subsequently, mapping target pairs to their
    respective means.

    Args:
        min_radius: the minimum distance allowed between paired plates.
        max_radius: the maximum distance allowed between paired plates.
    """

    _radius_prior: float
    _min_radius: float
    _max_radius: float

    def __init__(
        self,
        radius_prior: float,
        radius_range: Tuple[float, float],
    ):
        self._radius_prior = radius_prior
        self._min_radius, self._max_radius = radius_range

    def _satisfactory(self, a: Position[WorldFrame], b: Position[WorldFrame]) -> bool:
        return self._min_radius <= Position.distance(a, b) <= self._max_radius

    def _retrieve_center_estimate(
        self,
        builder: PlateOrbitBuilder[WorldFrame],
        target: InTrackedTarget,
        targets_set: MutableSet[InTrackedTarget],
    ) -> TimestampedPlateOrbit:
        satisfying_targets = [
            x
            for x in targets_set
            if self._satisfactory(target.latest_estimated_position, x.latest_estimated_position)
        ]

        best = min(
            satisfying_targets,
            key=lambda x: Position.distance(
                target.latest_estimated_position, x.latest_estimated_position
            ),
            default=None,
        )

        if best is None:
            estimated_orbit = builder.from_one_plate(target.latest_estimated_position)
        else:
            targets_set.remove(best)
            estimated_orbit = builder.from_two_plates(
                target.latest_estimated_position, best.latest_estimated_position
            )

        return TimestampedPlateOrbit(target.latest_update_timestamp, estimated_orbit)

    def group_targets(
        self, observer_state: ObserverState[WorldFrame], targets: List[InTrackedTarget]
    ) -> List[TimestampedPlateOrbit]:
        """
        Converts the provided target list to a list of timestamped center estimates.

        Iteratively computes a center estimate for each unpaired target remaining in the passed
        targets list. Targets are greedily paired with satisfying unpaired targets at each step. If
        a satisfactory pairing is found, the mean of the pair is appended to the returned list and
        both targets are no longer considered in future pairings. If no satisfactory pairing exists
        for a target, only the target's position is appended to the returned list.

        Args:
            targets: a list of observed targets.
        """
        builder = PlateOrbitBuilder(observer_state, self._radius_prior)
        targets_set: MutableSet[InTrackedTarget] = set(targets)
        orbit_estimates: List[TimestampedPlateOrbit] = []

        for target in targets:
            if target in targets_set:
                targets_set.remove(target)
                orbit_estimates.append(self._retrieve_center_estimate(builder, target, targets_set))

        return orbit_estimates
