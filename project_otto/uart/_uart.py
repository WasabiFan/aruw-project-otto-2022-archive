import struct
from enum import Enum
from typing import Any, Callable, Dict, Generic, Sequence, TypeVar
from warnings import warn

from project_otto.timestamps import Timestamp

from ._crc import crc8, crc16
from ._handler import RxHandler
from ._message import SerializableMessage
from ._serial import AbstractSerial

# Consts
HEADER_START = b"\xA5"
HEADER_SIZE = 4
MSG_TYPE_SIZE = 2
FOOTER_SIZE = 2

TimestampType = TypeVar("TimestampType", bound="Timestamp[Any]")


class States(Enum):
    """
    Enum for possible internal states of Transceiver class.
    """

    WAITING_FOR_HEADER = 0
    READING_HEADER = 1
    READING_BODY = 2


class Transceiver(Generic[TimestampType]):
    """
    General purpose UART.

    Collects, parses, and validates byte string packages according to the DJI message protocol.
    Isolates and passes data to appropriate handler using received message type. Can be unit-tested
    without port: internal buffer can be used to mock-receive data and send method also returns
    the sent data.

    Protocol: https://rm-static.djicdn.com/documents/19806/dadf3c8edffa31557376595027431039.pdf

    Args:
        msg_handlers: List of handler objects that the UART can call using their type attribute.
            Returns error if given list contains handlers which share a message type.
            CAUTION: Pyright type checking is essentially disabled for this parameter. Lists should
            be instances of subclasses of Handler and generics of ReadableMessage subclass objects.
            See tests for a rudimentary example.
        serial: Parameter which defines the serial port to read from/write to. Should always be
            _serial.Serial instance in implementation; _serial.AbstractSerial is for unit-testing.
    """

    last_header_receipt_timestamp: TimestampType
    get_current_time: Callable[[], TimestampType]

    def __init__(
        self,
        msg_handlers: Sequence[RxHandler[Any, TimestampType]],
        serial: AbstractSerial,
        get_current_time: Callable[[], TimestampType],
    ):

        # Register handlers into dictionary for easy lookup, make sure they don't collide
        self._handler_dict: Dict[int, RxHandler[Any, TimestampType]] = dict()
        for handler in msg_handlers:
            if self._handler_dict.get(handler.type_id) is not None:
                raise ValueError(
                    f"Given handlers \
{type(self._handler_dict.get(handler.type_id)).__name__} and \
{type(handler).__name__} share a msg type {handler.type_id}."
                )
            else:
                self._handler_dict[handler.type_id] = handler

        self.serial = serial
        self.get_current_time = get_current_time

        self._state = States.WAITING_FOR_HEADER
        self._enough_to_read = True

        # Memory for receiving
        self._msg_len = 0
        self._msg_running_crc16 = 0

    def send(self, msg: "SerializableMessage", seq_num: int = 0):
        """
        Generates byte string package and returns it. If port was given, transmits the package.

        Args:
            msg: message to encode
            seq_num: package sequence number.
        Returns:
            Byte string based on DJI message protocol.
        """
        data = msg.serialize()

        header = HEADER_START
        header += struct.pack("<HB", len(data), seq_num)
        header += struct.pack("B", crc8(header))

        body = struct.pack("<H", msg.get_type_id()) + data
        body += struct.pack("<H", crc16(header + body))

        package = header + body
        self.serial.write(package)

    def process_in(self):
        """
        Main receiver method. Attempts to process a single packet.

        Terminates either when a single package is successfully parsed, rejected, or has not yet
        been completely received.
        """
        self._enough_to_read = True

        # If nothing to do
        if self.serial.in_waiting == 0:
            self._enough_to_read = False
            return

        # Waiting for start of frame
        if self._state == States.WAITING_FOR_HEADER:

            if self.serial.read() == HEADER_START:
                self._state = States.READING_HEADER
                self.last_header_receipt_timestamp = self.get_current_time()

        # Block-process frame header
        if self._state == States.READING_HEADER:

            # If able to, read header
            if self.serial.in_waiting < HEADER_SIZE:
                self._enough_to_read = False
                return

            header_bytes = self.serial.read(HEADER_SIZE)
            header = struct.unpack("<HBB", header_bytes)

            self._msg_len = header[0]
            received_crc8 = header[2]

            # Validate header checksum; if fail, reject and drop frame
            calculated_crc8 = crc8(HEADER_START + header_bytes[:3])
            if calculated_crc8 != received_crc8:
                self._state = States.WAITING_FOR_HEADER
                return

            # For memory convenience
            self._msg_running_crc16 = crc16(HEADER_START + header_bytes)

            self._state = States.READING_BODY

        # Block-process message type, message data, and footer
        if self._state == States.READING_BODY:

            # If able to, read message type, data, and footer
            if self.serial.in_waiting < MSG_TYPE_SIZE + self._msg_len + FOOTER_SIZE:
                self._enough_to_read = False
                return

            msg_type_raw = self.serial.read(MSG_TYPE_SIZE)
            msg_data = self.serial.read(self._msg_len)
            received_crc16_raw = self.serial.read(FOOTER_SIZE)

            msg_type = struct.unpack("<H", msg_type_raw)[0]
            received_crc16 = struct.unpack("<H", received_crc16_raw)[0]

            # Validate footer checksum; if fail, reject and drop frame
            self._msg_running_crc16 = crc16(msg_type_raw + msg_data, self._msg_running_crc16)
            if self._msg_running_crc16 != received_crc16:
                self._state = States.WAITING_FOR_HEADER
                return

            # Execute appropriate handler
            handler = self._handler_dict.get(msg_type)
            if handler is None:
                warn(f"No handler for message of type {msg_type}, data {msg_data}.", RuntimeWarning)
            else:
                handler.handle(
                    handler.msg_class.parse(msg_data), self.last_header_receipt_timestamp
                )

            self.reset_states()

    def reset_states(self):
        """
        Clears states in anticipation of receiving further messages.
        """
        self._state = States.WAITING_FOR_HEADER
        self._enough_to_read = True
        self._msg_len = 0
        self._msg_running_crc16 = 0

    @property
    def enough_to_read(self):
        """
        Small flag for checking whether UART is "finished" processing.
        """
        return self._enough_to_read

    @property
    def handler_dict(self):
        """
        Returns dictionary of handlers and msg types.
        """
        return self._handler_dict
