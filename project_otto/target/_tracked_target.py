from project_otto.frames import WorldFrame
from project_otto.spatial import Position
from project_otto.time import Duration
from project_otto.timestamps import JetsonTimestamp


class TrackedTarget:
    """
    Represents the 3D position and velocity of a single target (plate).

    This class is only an abstract class of the TrackedTarget class. Vectors and Positions will
    have the attributes defined in spatial. All the method besides the constructor will
    throw a NotImplementedError exception.

    This class has (will have, in the future) internal state defining its
    position and velocity the last time it was updated. It will also store
    the timestamp at which it was last updated. We measure positions,
    provide them to this class over time, and it estimates where the target
    is and how fast it's moving.
    """

    def __init__(self, initial_position: Position[WorldFrame], initial_timestamp: JetsonTimestamp):
        """
        Constructor.

        Args:
            position: a spatial Position of a certain frame
            frametimestamp: a frametimestamp(may change)
        """
        pass

    @property
    def latest_estimated_position(self) -> Position[WorldFrame]:
        """
        Property getter.

        Returns:
            The current position from the most recent udpate.
        """
        raise NotImplementedError()

    @property
    def recent_velocity(self):
        """
        Property getter.

        Returns:
            The current velocity from the most recent update.
        """
        raise NotImplementedError()

    @property
    def recent_time_stamp(self) -> JetsonTimestamp:
        """
        Property getter.

        Returns:
            The current time stamp from the most recent update.
        """
        raise NotImplementedError()

    def extrapolate_position_into_future(self, time: Duration) -> Position[WorldFrame]:
        """
        Compute and returns a position of some passed in time in the future.

        Args:
            time: the time passed.

        Returns:
            The new position of the computation to fuse the past
            measurements with the current one.
        """
        raise NotImplementedError()

    def update_from_new_position_measurement(
        self, position: Position[WorldFrame], time_stamp: JetsonTimestamp
    ):
        """
        Setter for position and time_stamp.

        Args:
            position: the newly measured position.
            time_stamp: the newly measured time_stamp.

        Update the state of the object with passed in position and time_stamp.
        """
        raise NotImplementedError()
