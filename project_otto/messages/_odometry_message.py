"""Odometry Message."""
import struct
from dataclasses import dataclass

from project_otto.frames import TurretFrame
from project_otto.spatial import Position
from project_otto.timestamps import OdometryTimestamp
from project_otto.uart import ReadableMessage


@dataclass
class OdometryMessage(ReadableMessage):
    """
    Message that contains odometry data.

    Args:
        position: a :class:`Position` that represents the chassis position
        turret_pitch: a float representing the turret pitch
        turret_yaw: a float representing the turret yaw
        timestamp: a :class:`OdometryTimestamp` that represents
            the time the odometry data was recorded
    """

    position: Position[TurretFrame]
    turret_pitch: float
    turret_yaw: float
    timestamp: OdometryTimestamp

    @staticmethod
    def get_type_id():
        """
        Returns this message's type ID, 0x0001.
        """
        return 0x0001

    @classmethod
    def parse(cls, data: bytes) -> "OdometryMessage":
        """
        Method that parses a byte message and returns the results in a message dataclass.
        """
        packet_format: str = "<5fL"
        expected_size: int = struct.calcsize(packet_format)

        if len(data) != expected_size:
            raise ValueError(f"length of data must be {str(expected_size)}")

        x_pos, y_pos, z_pos, turret_pitch, turret_yaw, time = struct.unpack(packet_format, data)

        pos: Position[TurretFrame] = Position(x_pos, y_pos, z_pos)
        timestamp: OdometryTimestamp = OdometryTimestamp(time)

        return OdometryMessage(pos, turret_pitch, turret_yaw, timestamp)
