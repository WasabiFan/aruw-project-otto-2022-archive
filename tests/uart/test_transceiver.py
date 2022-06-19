from typing import List

import pytest
from pytest import raises, warns

from project_otto.time import TimeDomain, Timestamp
from project_otto.uart import (
    AbstractSerial,
    MessageParseUnhandledError,
    ReadableMessage,
    RxHandler,
    SerialBufferBytesDroppedError,
    SerializableMessage,
    Transceiver,
    TransceiverConfiguration,
)


# Fake class with buffers in place of incoming and outgoing signals.
class FakeSerial(AbstractSerial):
    def __init__(self):
        self.buffer_in = bytearray()
        self.buffer_out = bytearray()

    @property
    def in_waiting(self) -> int:
        return len(self.buffer_in)

    def read(self, size: int = 1) -> bytes:
        b = bytes(self.buffer_in[:size])
        del self.buffer_in[:size]
        return b

    def write(self, data: bytes):
        self.buffer_out.extend(data)

    def close(self):
        pass

    def fake_receive(self, data: bytes):
        self.buffer_in.extend(data)


class SuccessError(Exception):
    """
    Thrown when a call to FakeSerialBlocking would have blocked on read.
    """

    pass


class FakeSerialBlocking(AbstractSerial):
    """
    Fake class with buffers in place of incoming and outgoing signals.
    """

    def __init__(self):
        self.buffer_in = bytearray()
        self.buffer_out = bytearray()

    @property
    def in_waiting(self) -> int:
        raise Exception("Blocking mode requested in_waiting")

    def read(self, size: int = 1) -> bytes:
        if size > len(self.buffer_in):
            raise SuccessError()
        b = bytes(self.buffer_in[:size])
        del self.buffer_in[:size]
        return b

    def write(self, data: bytes):
        self.buffer_out.extend(data)

    def close(self):
        pass

    def fake_receive(self, data: bytes):
        self.buffer_in.extend(data)


class FakeTD(TimeDomain):
    pass


class FakeTimestamp(Timestamp[FakeTD]):
    pass


class M1S(SerializableMessage):
    @staticmethod
    def get_type_id():
        return 0x0001

    def serialize(self) -> bytes:
        return b"\x00"


class M1R(ReadableMessage):
    @staticmethod
    def get_type_id():
        return 0x0001

    data = b""

    @classmethod
    def parse(cls, data: bytes) -> "M1R":

        new_cls = cls()
        new_cls.data = data
        return new_cls


class H1(RxHandler[M1R, FakeTimestamp]):
    _msg_cls = M1R

    def __init__(self):
        self.payload_history = []
        self.timestamp_history = []

    def handle(self, msg: M1R, timestamp: FakeTimestamp):
        self.payload_history.append(msg.data)
        self.timestamp_history.append(timestamp)


class M2S(SerializableMessage):
    @staticmethod
    def get_type_id():
        return 0x0002

    def serialize(self) -> bytes:
        return b"\xff"


class M2R(ReadableMessage):
    @staticmethod
    def get_type_id():
        return 0x0002

    data = b""

    @classmethod
    def parse(cls, data: bytes) -> "M2R":

        new_cls = cls()
        new_cls.data = data
        return new_cls


class H2(RxHandler[M2R, FakeTimestamp]):
    _msg_cls = M2R

    def __init__(self):
        self.payload_history = []
        self.timestamp_history = []

    def handle(self, msg: M2R, timestamp: FakeTimestamp):
        self.payload_history.append(msg.data)
        self.timestamp_history.append(timestamp)


class CrashingM1R(ReadableMessage):
    """Message class whose parse method crashes."""

    @staticmethod
    def get_type_id():
        return 0x0001

    @classmethod
    def parse(cls, data: bytes) -> "CrashingM1R":
        raise Exception("Test error.")


class CrashingH1(RxHandler[CrashingM1R, FakeTimestamp]):
    """Handler that goes along with the message class whose parse method crashes."""

    _msg_cls = CrashingM1R

    def handle(self, msg: CrashingM1R, timestamp: FakeTimestamp):
        raise Exception("Can never get here.")


class ErrorM1R(ReadableMessage):
    """Message class that does along with a handler whose handle method crashes."""

    @staticmethod
    def get_type_id():
        return 0x0001

    data = b""

    @classmethod
    def parse(cls, data: bytes) -> "ErrorM1R":

        new_cls = cls()
        new_cls.data = data
        return new_cls


class ErrorH1(RxHandler[ErrorM1R, FakeTimestamp]):
    """Handler whose handle method crashes."""

    _msg_cls = ErrorM1R

    def handle(self, msg: ErrorM1R, timestamp: FakeTimestamp):
        raise Exception("Is not a MessageParseUnhandledError.")


###########################
# Sending & serialization #
###########################


def test__send__correct_msg():
    # Given
    config = TransceiverConfiguration(100)
    msg = M1S()
    serial = FakeSerial()
    uart = Transceiver(config, [], serial, lambda: FakeTimestamp(123))
    expected_bytes = bytes.fromhex("A501000068010000CA2F")

    # When
    uart.send(msg)

    # Then
    sent_bytes = bytes(serial.buffer_out)
    assert sent_bytes == expected_bytes


#################
# Basic parsing #
#################


@pytest.mark.parametrize(
    "message_data,expected_payloads",
    [
        ("A501000068010000CA2F", [b"\x00"]),  # basic correct message
        (
            "A501000068010000CA2FA5010000680100FFB220",
            [b"\x00", b"\xFF"],
        ),  # multiple messages back-to-back
        (
            "A5",
            [],
        ),  # start byte only causes process_in to attempt to read more data than queued
        # having received no messages
        ("A5010000", []),  # partial message, same as above
        ("A501000068", []),  # header only, same as above
        ("A5010000680100", []),  # partial message, same as above
    ],
)
def test__parsing__blocking(message_data: str, expected_payloads: List[bytes]):
    # Given
    config = TransceiverConfiguration(100)
    handler = H1()
    serial = FakeSerialBlocking()
    uart = Transceiver(config, [handler], serial, lambda: FakeTimestamp(123))
    received_bytes = bytes.fromhex(message_data)
    serial.fake_receive(received_bytes)

    # When
    with pytest.raises(SuccessError):
        uart.process_in(max_packets=None)

    # Then
    assert handler.payload_history == expected_payloads


@pytest.mark.parametrize(
    "message_data,expected_payloads",
    [
        ("A501000068010000CA2F", [b"\x00"]),  # basic correct message
        (
            "A501000068010000CA2FA5010000680100FFB220",
            [b"\x00", b"\xFF"],
        ),  # multiple messages back-to-back
        (
            "A5",
            [],
        ),  # start byte only causes process_in to return immediately having received no messages
        ("A5010000", []),  # partial message, same as above
        ("A501000068", []),  # header only, same as above
        ("A5010000680100", []),  # partial message, same as above
    ],
)
def test__parsing__nonblocking(message_data: str, expected_payloads: List[bytes]):
    # Given
    config = TransceiverConfiguration(100)
    handler = H1()
    serial = FakeSerial()
    uart = Transceiver(config, [handler], serial, lambda: FakeTimestamp(123))
    received_bytes = bytes.fromhex(message_data)
    serial.fake_receive(received_bytes)

    # When
    uart.process_in(max_packets=2)

    # Then
    assert handler.payload_history == expected_payloads


################
# Timestamping #
################


def test__timestamping__blocking():
    # Given
    config = TransceiverConfiguration(100)
    handler = H1()
    serial = FakeSerialBlocking()
    uart = Transceiver(config, [handler], serial, lambda: FakeTimestamp(123))
    received_bytes = bytes.fromhex("A501000068010000CA2F")
    serial.fake_receive(received_bytes)

    # When
    with pytest.raises(SuccessError):
        uart.process_in(max_packets=None)

    # Then
    assert handler.timestamp_history == [FakeTimestamp(123)]


def test__timestamping__nonblocking():
    # Given
    config = TransceiverConfiguration(100)
    handler = H1()
    serial = FakeSerial()
    uart = Transceiver(config, [handler], serial, lambda: FakeTimestamp(123))
    received_bytes = bytes.fromhex("A501000068010000CA2F")
    serial.fake_receive(received_bytes)

    # When
    uart.process_in(max_packets=1)

    # Then
    assert handler.timestamp_history == [FakeTimestamp(123)]


###############################
# Iterative nonblocking calls #
###############################


def test__process_in__partial_receive_nonblocking():
    # Given
    config = TransceiverConfiguration(100)
    handler = H1()
    serial = FakeSerial()
    uart = Transceiver(config, [handler], serial, lambda: FakeTimestamp(123))

    # When
    received_bytes = bytes.fromhex("A501000068010000CA2F")
    serial.fake_receive(received_bytes[:4])
    uart.process_in(max_packets=1)
    serial.fake_receive(received_bytes[4:])
    uart.process_in(max_packets=1)

    # Then
    assert handler.payload_history == [b"\x00"]


################
# Invalid CRCs #
################

# TODO: When mismatched CRCs are logged or notify the caller, add that side-effect to below tests


def test__process_in__mismatched_crc8_thrown_out_blocking():
    # Given
    config = TransceiverConfiguration(100)
    handler = H1()
    serial = FakeSerialBlocking()
    uart = Transceiver(config, [handler], serial, lambda: FakeTimestamp(123))
    received_bytes = bytes.fromhex("A5010000FF010000CA2F")
    serial.fake_receive(received_bytes)

    # When
    with pytest.raises(SuccessError):
        uart.process_in(max_packets=None)

    # Then
    assert handler.payload_history == []


def test__process_in__mismatched_crc8_thrown_out_nonblocking():
    # Given
    config = TransceiverConfiguration(100)
    handler = H1()
    serial = FakeSerial()
    uart = Transceiver(config, [handler], serial, lambda: FakeTimestamp(123))
    received_bytes = bytes.fromhex("A5010000FF010000CA2F")
    serial.fake_receive(received_bytes)

    # When
    uart.process_in(max_packets=1)

    # Then
    assert handler.payload_history == []


def test__process_in__mismatched_crc16_thrown_out_blocking():
    # Given
    config = TransceiverConfiguration(100)
    handler = H1()
    serial = FakeSerialBlocking()
    uart = Transceiver(config, [handler], serial, lambda: FakeTimestamp(123))
    received_bytes = bytes.fromhex("A501000068010000FFFF")
    serial.fake_receive(received_bytes)

    # When
    with pytest.raises(SuccessError):
        uart.process_in(max_packets=None)

    # Then
    assert handler.payload_history == []


def test__process_in__mismatched_crc16_thrown_out_nonblocking():
    # Given
    config = TransceiverConfiguration(100)
    handler = H1()
    serial = FakeSerial()
    uart = Transceiver(config, [handler], serial, lambda: FakeTimestamp(123))
    received_bytes = bytes.fromhex("A501000068010000FFFF")
    serial.fake_receive(received_bytes)

    # When
    uart.process_in(max_packets=1)

    # Then
    assert handler.payload_history == []


##################################
# Garbage bytes between messages #
##################################

# TODO: test for side-effects when logging or callbacks implemented


@pytest.mark.parametrize(
    "message_data,expected_payloads",
    [
        ("CAFEA501000068010000CA2F", [b"\x00"]),  # garbage bytes 0xCAFE before message
        (
            "A501000068010000CA2FCAFEA501000068010000CA2F",
            [b"\x00", b"\x00"],
        ),  # garbage bytes 0xCAFE between messages
    ],
)
def test__process_in__garbage_bytes_before_message_are_ignored_blocking(
    message_data: str, expected_payloads: List[bytes]
):
    # Given
    config = TransceiverConfiguration(100)
    handler = H1()
    serial = FakeSerialBlocking()
    uart = Transceiver(config, [handler], serial, lambda: FakeTimestamp(123))
    received_bytes = bytes.fromhex(message_data)
    serial.fake_receive(received_bytes)

    # When
    with pytest.raises(SuccessError):
        uart.process_in(max_packets=None)

    # Then
    assert handler.payload_history == expected_payloads


@pytest.mark.parametrize(
    "message_data,expected_payloads",
    [
        ("CAFEA501000068010000CA2F", [b"\x00"]),  # garbage bytes 0xCAFE before message
        (
            "A501000068010000CA2FCAFEA501000068010000CA2F",
            [b"\x00", b"\x00"],
        ),  # garbage bytes 0xCAFE between messages
    ],
)
def test__process_in__garbage_bytes_before_message_are_ignored_nonblocking(
    message_data: str, expected_payloads: List[bytes]
):
    # Given
    config = TransceiverConfiguration(100)
    handler = H1()
    serial = FakeSerial()
    uart = Transceiver(config, [handler], serial, lambda: FakeTimestamp(123))
    received_bytes = bytes.fromhex(message_data)
    serial.fake_receive(received_bytes)

    # When
    uart.process_in(max_packets=2)

    # Then
    assert handler.payload_history == expected_payloads


#####################
# Multiple handlers #
#####################


def test__process_in__multiple_handlers():
    class IncrementingCounter:
        def __init__(self):
            self._time = 0

        def return_incrementing_counter(self):
            self._time += 1
            return FakeTimestamp(self._time)

    # Given
    config = TransceiverConfiguration(100)
    handler1, handler2 = H1(), H2()
    handlers = [handler1, handler2]
    serial = FakeSerial()
    uart = Transceiver(config, handlers, serial, IncrementingCounter().return_incrementing_counter)
    msg1_bytes = bytes.fromhex("A501000068010000CA2F")
    msg2_bytes = bytes.fromhex("A5010000680200FFD6CF")
    serial.fake_receive(msg1_bytes)
    serial.fake_receive(msg2_bytes)

    # When
    uart.process_in(max_packets=2)

    # Then
    assert handler1.payload_history == [b"\x00"]
    assert handler2.payload_history == [b"\xFF"]
    assert handler1.timestamp_history == [FakeTimestamp(1)]
    assert handler2.timestamp_history == [FakeTimestamp(2)]


####################
# Invalid handlers #
####################


def test__process_in__warns_if_cannot_find_matching_handler():
    # Given
    config = TransceiverConfiguration(100)
    serial = FakeSerial()
    uart = Transceiver(config, [], serial, lambda: FakeTimestamp(123))
    msg_bytes = bytes.fromhex("A501000068010000CA2F")
    serial.fake_receive(msg_bytes)

    # When
    with warns(RuntimeWarning) as warn_info:
        uart.process_in(max_packets=1)

    # Then
    assert str(warn_info[0].message) == "No handler for message of type 1, data b'\\x00'."


def test__process_in__raises_parse_error_and_wraps_it():
    """
    Tests if process_in raises a MessageParseUnhandledError given that the parse
    method of a ReadableMessage throws an exception.
    """

    # Given handler where parse() crashes and fake serial and uart
    config = TransceiverConfiguration(100)
    handler1 = CrashingH1()
    serial = FakeSerial()
    uart = Transceiver(config, [handler1], serial, lambda: FakeTimestamp(123))
    msg_bytes = bytes.fromhex("A501000068010000CA2F")
    serial.fake_receive(msg_bytes)

    # When process_in wraps the error and throws a MessageParseUnhandledError
    with pytest.raises(MessageParseUnhandledError) as error_info:
        uart.process_in(max_packets=1)

    # Assure that the error message is the one attributed to a MessageParseUnhandledError
    assert str(error_info.value) == "Unable to parse message."


def test__process_in__raises_non_parse_error_and_does_not_wrap_it():
    """
    Tests if process_in does not raise a MessageParseUnhandledError given that the handle
    method of a ReadableMessage throws an exception.
    """

    # Given handler where handle() crashes and fake serial and uart
    config = TransceiverConfiguration(100)
    handler1 = ErrorH1()
    serial = FakeSerial()
    uart = Transceiver(config, [handler1], serial, lambda: FakeTimestamp(123))

    msg_bytes = bytes.fromhex("A501000068010000CA2F")
    serial.fake_receive(msg_bytes)

    # When process_in throws an Exception that is not related to parse() failing
    with pytest.raises(Exception) as error_info:
        uart.process_in(max_packets=1)

    # Assure that the error message is NOT the one attributed to a MessageParseUnhandledError
    # That is, error_info.value != "Unable to parse message"
    assert str(error_info.value) == "Is not a MessageParseUnhandledError."


def test__init__raises_error_on_handler_type_collision():
    # Given
    config = TransceiverConfiguration(100)
    handler1, handler2 = H1(), H1()
    serial = FakeSerial()

    # When
    with raises(ValueError) as exc_info:
        _ = Transceiver(config, [handler1, handler2], serial, lambda: FakeTimestamp(123))

    # Then
    assert str(exc_info.value) == "Given handlers H1 and H1 share a msg type 1."


#################
# Dropped bytes #
#################


class OverflowingMockSerial(AbstractSerial):
    raised_overflow_error = False
    fake_in_waiting = 0

    def __init__(self):
        self.buffer_in = bytearray()
        self.buffer_out = bytearray()

    @property
    def in_waiting(self) -> int:
        return self.fake_in_waiting

    def read(self, size: int = 1) -> bytes:
        if size > len(self.buffer_in):
            # at end of buffer, raise a drop error to simulate an interrupted stream
            self.raised_overflow_error = True
            raise SerialBufferBytesDroppedError()

        b = bytes(self.buffer_in[:size])
        del self.buffer_in[:size]
        self.fake_in_waiting -= size
        return b

    def write(self, data: bytes):
        raise NotImplementedError()

    def close(self):
        pass

    def fake_receive(self, data: bytes):
        self.buffer_in.extend(data)
        self.fake_in_waiting += len(data)


@pytest.mark.parametrize(
    "truncated_data_before_message",
    [
        "",  # Overflow when reading start byte
        "A501",  # Overflow when reading header
        "A501000068010000",  # Overflow when reading body
    ],
)
def test__process_in__lost_bytes_overflow_error_trigger_scanning_restart(
    truncated_data_before_message: str,
):
    # Given
    valid_message = "A501000068010000CA2F"

    config = TransceiverConfiguration(100)
    handler = H1()
    serial = OverflowingMockSerial()
    uart = Transceiver(config, [handler], serial, lambda: FakeTimestamp(123))

    initial_received_bytes = bytes.fromhex(truncated_data_before_message)
    serial.fake_receive(initial_received_bytes)
    serial.fake_in_waiting = len(truncated_data_before_message) + len(valid_message)

    # When an overflow is encountered
    uart.process_in(max_packets=1)
    # and when a valid message immediately follows
    valid_received_bytes = bytes.fromhex(valid_message)
    serial.fake_receive(valid_received_bytes)
    uart.process_in(max_packets=1)

    # Then the valid message was received
    assert serial.raised_overflow_error
    assert handler.payload_history == [b"\00"]


@pytest.mark.parametrize(
    "truncated_data_before_message",
    [
        "A5",
        "A501",
        "A501FF",
    ],
)
def test__process_in__scan_starts_immediately_after_errant_sentinel_byte(
    truncated_data_before_message: str,
):
    # Given
    valid_message = "A501000068010000CA2F"

    config = TransceiverConfiguration(100)
    handler = H1()
    serial = FakeSerial()
    uart = Transceiver(config, [handler], serial, lambda: FakeTimestamp(123))

    initial_received_bytes = bytes.fromhex(truncated_data_before_message) + bytes.fromhex(
        valid_message
    )
    serial.fake_receive(initial_received_bytes)

    # When we receive an errant sentinel byte preceding a valid message
    uart.process_in(max_packets=2)

    # Then the valid message was received
    assert handler.payload_history == [b"\00"]
