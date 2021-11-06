from abc import ABC, abstractmethod

import serial  # type: ignore

BAUD_RATE = 115200
PORT_NAME = "/dev/ttyTHS0"
TIMEOUT = 0.1


class AbstractSerial(ABC):
    """
    Abstract serial class. Used only for unit testing the UART. Refer to the Serial class below.
    """

    @property
    @abstractmethod
    def in_waiting(self) -> int:
        """
        Returns number of bytes in the receiver buffer.
        """
        pass

    @abstractmethod
    def read(self, size: int = 1) -> bytes:
        """
        Returns size bytes from port.
        """
        pass

    @abstractmethod
    def write(self, data: bytes):
        """
        Sends bytes through port.
        """
        pass

    @abstractmethod
    def close(self):
        """
        Closes port.
        """
        pass


class Serial(AbstractSerial):
    """
    Simple type-explicit wrapper for serial.Serial library object.
    """

    def __init__(self):

        self.port = serial.Serial(
            PORT_NAME,
            baudrate=BAUD_RATE,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=TIMEOUT,
        )

        if not self.port.is_open:
            self.port.open()

    @property
    def in_waiting(self) -> int:
        """
        Returns number of bytes in receiving buffer.
        """
        in_waiting: int = self.port.in_waiting
        return in_waiting

    def read(self, size: int = 1) -> bytes:
        """
        Returns size bytes from buffer.
        """
        data: bytes = self.port.read(size)
        return data

    def write(self, data: bytes):
        """
        Sends bytes through port.
        """
        self.port.write(data)

    def close(self):
        """
        Closes port.
        """
        self.port.close()
