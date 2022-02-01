import struct
from dataclasses import dataclass

from project_otto.frames import WorldFrame
from project_otto.spatial import Position, Vector
from project_otto.timestamps import OdometryTimestamp
from project_otto.uart import SerializableMessage


@dataclass
class AutoAimTargetUpdateMessage(SerializableMessage):
    """
    Class for sending auto aim target updates to MCB.

    Args:
        position: Position object describing the position of the auto aim target
        velocity: Vector object describing the current velocity of the auto aim target
        acceleration: Vector object describing the current acceleration of the auto aim target
        has_target: bool that is True if there is a valid target to aim at, False otherwise
        mcb_timestamp: OdometryTimestamp object describing the MCB timestamp at which this
        target data was calculated.
    """

    position: Position[WorldFrame]
    velocity: Vector[WorldFrame]
    acceleration: Vector[WorldFrame]
    has_target: bool
    mcb_timestamp: OdometryTimestamp

    @staticmethod
    def get_type_id():
        """
        Returns this message's type ID, 0x0002.
        """
        return 0x0002

    def serialize(self) -> bytes:
        """
        Encodes auto aim target update data into a byte string.

        Returns:
            bytes: (positionX, positionY, positionZ,
            velocityX, velocityY, velocityZ,
            accelerationX, accelerationY, accelerationZ,
            has_target,
            mcb_timestamp)

            The data format is:
            (9x float (4 bytes each), boolean (1 byte), unsigned int (4 bytes))
        """
        return struct.pack(
            "<9f?I",
            *self.position.as_tuple(),
            *self.velocity.as_tuple(),
            *self.acceleration.as_tuple(),
            self.has_target,
            self.mcb_timestamp.time_microsecs
        )
