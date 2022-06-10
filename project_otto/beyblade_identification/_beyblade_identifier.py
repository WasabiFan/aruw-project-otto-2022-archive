from typing import Dict, Generic, List, Optional, Sequence, TypeVar

from project_otto.spatial import Position
from project_otto.target_tracker import TrackedTarget
from project_otto.timestamps import JetsonTimestamp

from ._beyblade_indicator import BeybladeIndicator
from ._config import BeybladeIdentifierConfiguration
from ._pulse_estimator import PulseEstimator

InTrackedTarget = TypeVar("InTrackedTarget", bound="TrackedTarget")


class BeybladeIdentifier(Generic[InTrackedTarget]):
    """
    Represents the beyblade identifier state.

    Beyblade identifiers maintain a map from robots to their corresponding beyblade indicators.
    At each time step, the update method is intended to be called with two lists corresponding to
    robot tracked targets and plate tracked targets. Each plate is associated with a robot iff the
    distance in 3d space between the plate and robot is below the max_radius in the provided
    BeybladeIdentifierConfiguration. Furthermore, for each robot, deemed beyblading by its
    corresponding beyblade indicator, a pulse estimator is maintained estimating the behavior of
    its orbiting plates.

    Args:
        config: the configuration for the beyblade identifier.
    """

    _config: BeybladeIdentifierConfiguration
    _beyblade_indicators: Dict[InTrackedTarget, BeybladeIndicator[JetsonTimestamp]]
    _pulse_estimators: Dict[InTrackedTarget, PulseEstimator[JetsonTimestamp]]

    def __init__(self, config: BeybladeIdentifierConfiguration):
        self._config = config
        self._beyblade_indicators = {}
        self._pulse_estimators = {}

    def _construct_indicator(
        self, time_step: JetsonTimestamp
    ) -> BeybladeIndicator[JetsonTimestamp]:
        return BeybladeIndicator(
            self._config.indicator_threshold,
            time_step,
            self._config.enter_interpolation_coefficient,
            self._config.exit_interpolation_coefficient,
        )

    def _construct_estimator(self, time_step: JetsonTimestamp) -> PulseEstimator[JetsonTimestamp]:
        return PulseEstimator(
            self._config.pulse_interval_prior,
            self._config.pulse_duration_prior,
            time_step,
            self._config.enter_interpolation_coefficient,
        )

    def _compute_current_beyblade_indicators(
        self, robots: Sequence[InTrackedTarget], plates: Sequence[InTrackedTarget]
    ) -> Dict[InTrackedTarget, bool]:
        def average(xs: List[float]) -> float:
            return sum(xs) / len(xs) if xs else 0.0

        relative_velocities: Dict[InTrackedTarget, List[float]] = {robot: [] for robot in robots}
        for plate in plates:
            robot = min(
                robots,
                key=lambda x: Position.distance(
                    plate.latest_estimated_position, x.latest_estimated_position
                ),
                default=None,
            )

            robot_match = (
                robot is not None
                and Position.distance(
                    robot.latest_estimated_position, plate.latest_estimated_position
                )
                <= self._config.max_radius
            )

            if robot is not None and robot_match:
                relative = robot.latest_estimated_velocity - plate.latest_estimated_velocity
                relative_velocities[robot].append(relative.magnitude())

        threshold = self._config.relative_velocity_magnitude_threshold
        beyblade_indicators = {
            robot: average(relative_velocities) >= threshold
            and robot.latest_estimated_position.z <= self._config.indicator_z_rejection_threshold
            for robot, relative_velocities in relative_velocities.items()
        }

        return beyblade_indicators

    def _compute_current_pulse_indicators(
        self, beyblading_robots: Sequence[InTrackedTarget], plates: Sequence[InTrackedTarget]
    ) -> Dict[InTrackedTarget, bool]:
        pulse_indicators: Dict[InTrackedTarget, bool] = {}
        for robot in beyblading_robots:
            nearest_plate = min(
                plates,
                key=lambda x: Position.distance(
                    robot.latest_estimated_position, x.latest_estimated_position
                ),
                default=None,
            )

            pulse_indicator = (
                nearest_plate is not None
                and Position.distance(
                    robot.latest_estimated_position, nearest_plate.latest_estimated_position
                )
                <= self._config.pulse_indicator_target_radius
            )

            pulse_indicators[robot] = pulse_indicator

        return pulse_indicators

    def update(self, robots: Sequence[InTrackedTarget], plates: Sequence[InTrackedTarget]):
        """
        Updates the identifier state based on new robot and plate detections.

        Args:
            robots: list of tracked targets corresponding to robots.
            plates: list of tracked targets corresponding to plates.
        """
        # Update beyblade identification indicators

        self._beyblade_indicators = {
            robot: self._beyblade_indicators[robot]
            if robot in self._beyblade_indicators
            else self._construct_indicator(robot.latest_update_timestamp)
            for robot in robots
        }

        current_beyblade_indicators = self._compute_current_beyblade_indicators(robots, plates)

        for robot in robots:
            indicator = current_beyblade_indicators[robot]
            self._beyblade_indicators[robot].update(indicator, robot.latest_update_timestamp)

        # Update beyblade pulse estimators

        beyblading_robots = [robot for robot in robots if self.is_robot_beyblading(robot)]

        self._pulse_estimators = {
            robot: self._pulse_estimators[robot]
            if robot in self._pulse_estimators
            else self._construct_estimator(robot.latest_update_timestamp)
            for robot in beyblading_robots
        }

        current_pulse_indicators = self._compute_current_pulse_indicators(beyblading_robots, plates)

        for robot in beyblading_robots:
            indicator = current_pulse_indicators[robot]
            self._pulse_estimators[robot].update(indicator, robot.latest_update_timestamp)

    def is_robot_beyblading(self, robot: InTrackedTarget) -> bool:
        """
        Returns a boolean corresponding to whether the robot has been identified as beyblading.

        Args:
            robot: the robot to check for beyblading behavior
        Returns: true iff the robot is tracked and is exhibiting beyblading behavior.
        """
        return robot in self._beyblade_indicators and self._beyblade_indicators[robot].value

    def pulse_estimator_for(
        self, robot: InTrackedTarget
    ) -> Optional[PulseEstimator[JetsonTimestamp]]:
        """
        Conditionally returns the pulse estimator associated with the provided robot.

        Args:
            robot: the robot for which the associated pulse estimator is desired.
        Returns: the associated pulse estimator if the robot is beyblading, otherwise None.
        """
        return self._pulse_estimators[robot] if robot in self._pulse_estimators else None
