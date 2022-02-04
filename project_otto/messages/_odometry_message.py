"""Odometry Message."""
import struct
from dataclasses import dataclass

from project_otto.uart import ReadableMessage


@dataclass
class OdometryMessage(ReadableMessage):
    """
    Message that contains odometry data.

    Args:
        x_pos: a float that represents the chassis x position
        y_pos: a float that represents the chassis y position
        z_pos: a float that represents the chassis z position
        turret_pitch: a float (in degrees) representing the turret pitch
        turret_yaw: a float (in degrees) representing the turret yaw
        time: a int representing the odometry timestamp of this message
    """

    x_pos: float
    y_pos: float
    z_pos: float
    turret_pitch: float
    turret_yaw: float
    time: int

    @staticmethod
    def get_type_id() -> int:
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

        return OdometryMessage(x_pos, y_pos, z_pos, turret_pitch, turret_yaw, time)
