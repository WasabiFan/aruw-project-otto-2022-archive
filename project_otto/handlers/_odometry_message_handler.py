import logging
import math

from project_otto.frames import WorldFrame
from project_otto.messages import OdometryMessage
from project_otto.odometry import OdometryState
from project_otto.spatial import Orientation, Position
from project_otto.time import BufferEntryTooOldError, TimestampedHistoryBuffer
from project_otto.timestamps import JetsonTimestamp, OdometryTimestamp
from project_otto.uart import RxHandler

# TODO: https://gitlab.com/aruw/vision/project-otto/-/issues/205
ODOMETRY_MANUAL_TIME_OFFSET_USECS = 9_000


class OdometryMessageHandler(RxHandler[OdometryMessage, JetsonTimestamp]):
    """
    Handler for OdometryMessage.

    Args:
        odometry_buffer:
            a :class:`TimestampedHistoryBuffer[JetsonTimestamp, OdometryState]`
            into which received :class:`OdometryState` objects should be put.
    """

    _msg_cls = OdometryMessage

    def __init__(self, odometry_buffer: TimestampedHistoryBuffer[JetsonTimestamp, OdometryState]):
        self._odometry_buffer = odometry_buffer

    def handle(self, msg: OdometryMessage, timestamp: JetsonTimestamp):
        """
        Handle an OdometryMessage.

        Load the data from the given OdometryMessage into a OdometryState object,
        then add that object into the odometry TimestampedHistoryBuffer.

        Args:
            msg: an :class:`OdometryMessage`.
            timestamp: an :class:`JetsonTimestamp` that represents the time
            that this message was received.
        """
        position = Position[WorldFrame](msg.x_pos, msg.y_pos, msg.z_pos)
        orientation = Orientation[WorldFrame].from_euler_angles(
            0, math.radians(msg.turret_pitch), math.radians(msg.turret_yaw)
        )
        odometry_timestamp = OdometryTimestamp(msg.time - ODOMETRY_MANUAL_TIME_OFFSET_USECS)

        odometry_state = OdometryState(position, orientation, odometry_timestamp)

        try:
            self._odometry_buffer.add(timestamp, odometry_state)
        except BufferEntryTooOldError[JetsonTimestamp] as e:
            logging.warn(f"Failed to register new odometry data: {e}")
