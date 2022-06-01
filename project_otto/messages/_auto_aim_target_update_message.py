import struct
from dataclasses import dataclass
from typing import List

from project_otto.frames import WorldFrame
from project_otto.spatial import Position, Vector
from project_otto.target_selection._fire_rate import FireRate
from project_otto.time import Duration
from project_otto.timestamps import OdometryTimestamp
from project_otto.uart import SerializableMessage


@dataclass
class TargetUpdateTurretState:
    """
    Class for sending auto aim target updates to MCB.

    Args:
        position: Position object describing the position of the auto aim target
        velocity: Vector object describing the current velocity of the auto aim target
        acceleration: Vector object describing the current acceleration of the auto aim target
        has_target: bool that is True if there is a valid target to aim at, False otherwise
        mcb_timestamp:
            OdometryTimestamp object describing the MCB timestamp at which this target data was
            calculated.
        recommend_use_timed_shots: whether timing shots is recommended.
        target_hit_time_offset: the duration from the current time to the next pulse center.
        target_pulse_interval: the estimated interval between pulse centers.
        target_window_duration: the estimated duration of a pulse.
    """

    position: Position[WorldFrame]
    velocity: Vector[WorldFrame]
    acceleration: Vector[WorldFrame]
    has_target: bool
    mcb_timestamp: OdometryTimestamp
    fire_rate: FireRate
    recommend_use_timed_shots: bool
    target_hit_time_offset: Duration
    target_pulse_interval: Duration
    target_window_duration: Duration

    @classmethod
    def without_target(cls, mcb_timestamp: OdometryTimestamp) -> "TargetUpdateTurretState":
        """
        Creates a new AutoAimTargetUpdateMessage with no target present.

        Args:
            mcb_timestamp: the timestamp of the odometry used to compute this result.
        """
        return cls(
            Position[WorldFrame](0, 0, 0),
            Vector[WorldFrame](0, 0, 0),
            Vector[WorldFrame](0, 0, 0),
            False,
            mcb_timestamp,
            FireRate(0),
            False,
            Duration(0),
            Duration(0),
            Duration(0),
        )

    @classmethod
    def with_target(
        cls,
        position: Position[WorldFrame],
        velocity: Vector[WorldFrame],
        acceleration: Vector[WorldFrame],
        mcb_timestamp: OdometryTimestamp,
        fire_rate: FireRate,
    ) -> "TargetUpdateTurretState":
        """
        Creates a new AutoAimTargetUpdateMessage communicating a selected target's estimated state.

        Args:
            position: the target's position.
            velocity: the target's velocity.
            acceleration: the target's acceleration.
            mcb_timestamp: the timestamp of the odometry used to compute this result.
            fire_rate: a suggestion for the amount of ammunition to launch
        """
        return cls(
            position,
            velocity,
            acceleration,
            True,
            mcb_timestamp,
            fire_rate,
            False,
            Duration(0),
            Duration(0),
            Duration(0),
        )

    @classmethod
    def with_timed_shots(
        cls,
        position: Position[WorldFrame],
        velocity: Vector[WorldFrame],
        acceleration: Vector[WorldFrame],
        mcb_timestamp: OdometryTimestamp,
        target_hit_time_offset: Duration,
        target_pulse_interval: Duration,
        target_window_duration: Duration,
        fire_rate: FireRate,
    ) -> "TargetUpdateTurretState":
        """
        Creates a new TargetUpdateTurretState communicating a pulsing target's estimated state.

        Args:
            position: the target's position.
            velocity: the target's velocity.
            acceleration: the target's acceleration.
            mcb_timestamp: the timestamp of the odometry used to compute this result.
            fire_rate: a suggestion for the amount of ammunition to launch
            target_hit_time_offset: the duration from the current time to the next pulse center.
            target_pulse_interval: the estimated interval between pulse centers.
            target_window_duration: the estimated duration of a pulse.
        """
        return cls(
            position,
            velocity,
            acceleration,
            True,
            mcb_timestamp,
            fire_rate,
            True,
            target_hit_time_offset,
            target_pulse_interval,
            target_window_duration,
        )

    def serialize(self) -> bytes:
        """
        Encodes auto aim target update data into a byte string.

        The data format is: (9x float (4 bytes each),
        boolean (1 byte),
        unsigned int (4 bytes),
        boolean (1 byte),
        3x unsigned int (4 bytes each))

        Returns:
            bytes: (positionX, positionY, positionZ,
            velocityX, velocityY, velocityZ,
            accelerationX, accelerationY, accelerationZ,
            has_target,
            mcb_timestamp,
            recommend_use_time_shots,
            target_hit_time_offset,
            target_pulse_interval,
            target_window_duration)


        """
        return struct.pack(
            "<9f?IB?III",
            *self.position.as_tuple(),
            *self.velocity.as_tuple(),
            *self.acceleration.as_tuple(),
            self.has_target,
            self.mcb_timestamp.time_microsecs,
            self.fire_rate.value,
            self.recommend_use_timed_shots,
            self.target_hit_time_offset.duration_microsecs,
            self.target_pulse_interval.duration_microsecs,
            self.target_window_duration.duration_microsecs,
        )


@dataclass
class AutoAimTargetUpdateMessage(SerializableMessage):
    """
    Class for sending auto aim target updates to MCB.

    Args:
        turret_targets: the list of targets, with indices corresponding to turret IDs
    """

    turret_targets: List[TargetUpdateTurretState]

    @staticmethod
    def get_type_id():
        """
        Returns this message's type ID, 0x0002.
        """
        return 0x0002

    def serialize(self) -> bytes:
        """
        Encodes auto aim target update data into a byte string.
        """
        return b"".join([target.serialize() for target in self.turret_targets])
