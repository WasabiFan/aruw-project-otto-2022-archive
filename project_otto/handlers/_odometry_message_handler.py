import logging
import math
from typing import Dict, Optional

from project_otto.frames import (
    TurretBaseReferencePointFrame,
    TurretYawReferencePointFrame,
    WorldFrame,
)
from project_otto.messages import OdometryMessage
from project_otto.odometry import ChassisOdometryState, TurretOdometryState
from project_otto.spatial import Orientation, Position
from project_otto.time import BufferEntryTooOldError, Duration, TimestampedHistoryBuffer
from project_otto.timestamps import JetsonTimestamp, OdometryTimestamp
from project_otto.turret import Turret, TurretId
from project_otto.uart import RxHandler

# TODO: https://gitlab.com/aruw/vision/project-otto/-/issues/205
ODOMETRY_MANUAL_TIME_OFFSET_USECS = 9_000


class OdometryTimestampMonotonicityError(Exception):
    """
    Exception indicating that received odometry chassis timestamps were not monotone.

    Raised when an odometry message handler receives messages with timestamps which are not montone.
    """

    def __init__(
        self, new_timestamp: OdometryTimestamp, existing_latest_timestamp: OdometryTimestamp
    ):
        self.new_timestamp = existing_latest_timestamp
        super().__init__(
            f"Provided entry with timestamp {new_timestamp} is not greater than or equal to "
            + f"existing latest timestamp {existing_latest_timestamp}"
        )


class OdometryMessageHandler(RxHandler[OdometryMessage, JetsonTimestamp]):
    """
    Handler for OdometryMessage.

    Args:
        chassis:
            A :class:`TimestampedHistoryBuffer[JetsonTimestamp, OdometryState]` into which
            received chassis information is put into.
        turrets:
            a dictionary from :class:'TurretId' to :class:`TimestampedHistoryBuffe
            [JetsonTimestamp, OdometryState]` into which received :class:`TurretOdometryState`
            objects should be put.
    """

    _msg_cls = OdometryMessage

    _latest_chassis_timestamp: Optional[OdometryTimestamp]
    _chasis: TimestampedHistoryBuffer[JetsonTimestamp, ChassisOdometryState]
    _turrets: Dict[TurretId, Turret]

    def __init__(
        self,
        chassis: TimestampedHistoryBuffer[JetsonTimestamp, ChassisOdometryState],
        turrets: Dict[TurretId, Turret],
    ):
        self._latest_chassis_timestamp = None
        self._chassis = chassis
        self._turrets = turrets

    def handle(self, msg: OdometryMessage, timestamp: JetsonTimestamp):
        """
        Handle an OdometryMessage.

        Load the data from the given OdometryMessage into several states. One ChassisOdometryState
        with chassis information and one TurretOdometryState for each turret info is constructed
        and then placed into their appropriate buffers.

        Args:
            msg: an :class:`OdometryMessage`.
            timestamp: an :class:`JetsonTimestamp` that represents the time
            that this message was received.
        """
        chassis_position = Position[WorldFrame](msg.x_pos, msg.y_pos, msg.z_pos)
        chassis_timestamp = OdometryTimestamp(msg.time)

        if self._latest_chassis_timestamp and chassis_timestamp < self._latest_chassis_timestamp:
            raise OdometryTimestampMonotonicityError(
                chassis_timestamp, self._latest_chassis_timestamp
            )
        self._latest_chassis_timestamp = chassis_timestamp

        # print(msg)
        chassis_orientation = Orientation[WorldFrame].from_euler_angles(
            math.radians(msg.roll), math.radians(msg.pitch), math.radians(msg.yaw)
        )
        chassis_odometry_state = ChassisOdometryState(
            chassis_position, chassis_orientation, chassis_timestamp
        )

        try:
            self._chassis.add(
                timestamp - Duration(ODOMETRY_MANUAL_TIME_OFFSET_USECS), chassis_odometry_state
            )
        except BufferEntryTooOldError[JetsonTimestamp] as e:
            e: BufferEntryTooOldError[JetsonTimestamp]
            logging.warn(f"Failed to register new chassis odometry data: {e}")

        for id, turret in self._turrets.items():
            if id.id < 0 or id.id >= len(msg.turrets):
                logging.warn(f"Turret id {id} invalid for incoming odometry message.")
                continue
            turret_data = msg.turrets[id.id]
            turret_pitch = Orientation[TurretYawReferencePointFrame].from_euler_angles(
                0, math.radians(turret_data[1]), 0
            )
            turret_yaw = Orientation[TurretBaseReferencePointFrame].from_euler_angles(
                0,
                0,
                math.radians(turret_data[2]),
            )
            turret_timestamp = OdometryTimestamp(turret_data[0])

            turret_odometry_state = TurretOdometryState(turret_pitch, turret_yaw, turret_timestamp)
            try:
                turret.odometry_buffer.add(
                    timestamp - Duration(ODOMETRY_MANUAL_TIME_OFFSET_USECS), turret_odometry_state
                )
            except BufferEntryTooOldError as e:
                e: BufferEntryTooOldError[JetsonTimestamp]
                logging.warning(f"Failed to register new turret {id} odometry data: {e}")
