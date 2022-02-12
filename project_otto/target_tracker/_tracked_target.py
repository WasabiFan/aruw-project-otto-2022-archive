from abc import abstractmethod

from project_otto.frames import WorldFrame
from project_otto.spatial import Position, Vector
from project_otto.target_tracker._config import TargetConfiguration
from project_otto.timestamps import JetsonTimestamp


class TrackedTarget:
    """
    Represents the 3D position and velocity of a single target (plate).

    This class has an internal state which estimates its position, velocity, and acceleration the
    last time it was updated. It can extrapolate its position into a future timestamp and updates
    its internal state given new positional measurements.

    """

    def __init__(
        self,
        config: TargetConfiguration,
        initial_position: Position[WorldFrame],
        initial_timestamp: JetsonTimestamp,
    ):
        self._last_measured_timestamp = initial_timestamp

    @property
    def latest_estimated_position(self) -> Position[WorldFrame]:
        """
        Property getter.

        Returns:
            The current position from the most recent update.
        """
        raise NotImplementedError

    @property
    def latest_estimated_velocity(self) -> Vector[WorldFrame]:
        """
        Property getter.

        Returns:
            The current velocity from the most recent update.
        """
        raise NotImplementedError

    @property
    def latest_time_stamp(self) -> JetsonTimestamp:
        """
        Property getter.

        Returns:
            The current time stamp from the most recent update.
        """
        raise NotImplementedError

    @property
    def last_measured_timestamp(self) -> JetsonTimestamp:
        """
        Returns how much time has passed since the target was last updated from measurement.
        """
        return self._last_measured_timestamp

    def extrapolate_position(self, timestamp: JetsonTimestamp) -> Position[WorldFrame]:
        """
        Extrapolates position at some future time.

        Args:
            timestamp: the time to extrapolate position at.
        Returns:
            The estimated position.
        """
        raise NotImplementedError

    @abstractmethod
    def update_from_new_position_measurement(
        self, position: Position[WorldFrame], timestamp: JetsonTimestamp
    ):
        """
        Updates position, velocity, and acceleration using measured position and timestamp.

        Args:
            position: the newly measured position.
            timestamp: the time to update to.
        """
        self._last_measured_timestamp = timestamp

    def update_from_extrapolation(self, timestamp: JetsonTimestamp):
        """
        Updates target state using un-filtered extrapolation in absence of a new measurement.

        Args:
            timestamp: the time to update to.
        """
        raise NotImplementedError
