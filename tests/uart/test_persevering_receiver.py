import pytest

from project_otto.time import TimeDomain, Timestamp
from project_otto.uart import (
    AbstractSerial,
    PerseveringReceiver,
    ReadableMessage,
    RxHandler,
    SerializableMessage,
    Transceiver,
    TransceiverConfiguration,
)


class FakeTD(TimeDomain):
    pass


class FakeTimestamp(Timestamp[FakeTD]):
    pass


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


class FakeSerializableMsg(SerializableMessage):
    @staticmethod
    def get_type_id():
        return 0x0001

    def serialize(self) -> bytes:
        return b"\x00"


class CrashingMsg(ReadableMessage):
    """Message class whose parse method crashes."""

    @staticmethod
    def get_type_id():
        return 0x0001

    @classmethod
    def parse(cls, data: bytes) -> "CrashingMsg":
        raise Exception("Test error.")


class CrashingHandler(RxHandler[CrashingMsg, FakeTimestamp]):
    """Handler that goes along with the message class whose parse method crashes."""

    _msg_cls = CrashingMsg

    def handle(self, msg: CrashingMsg, timestamp: FakeTimestamp):
        raise Exception("Can never get here.")


class ErrorMsg(ReadableMessage):
    """Message class that does along with a handler whose handle method crashes."""

    @staticmethod
    def get_type_id():
        return 0x0001

    data = b""

    @classmethod
    def parse(cls, data: bytes) -> "ErrorMsg":

        new_cls = cls()
        new_cls.data = data
        return new_cls


class ErrorHandler(RxHandler[ErrorMsg, FakeTimestamp]):
    """Handler whose handle method crashes."""

    _msg_cls = ErrorMsg

    def handle(self, msg: ErrorMsg, timestamp: FakeTimestamp):
        raise Exception("Is not a MessageParseUnhandledError.")


def test__process_in__does_not_raise_exception_for_less_than_five_parse_errors():
    """
    Tests if process_in does not raise an exception for any messages that failed to
    parse before the 5th message.
    """

    config = TransceiverConfiguration(100)
    handler = CrashingHandler()
    serial = FakeSerial()
    transceiver = Transceiver(config, [handler], serial, lambda: FakeTimestamp(123))
    persevering_receiver = PerseveringReceiver(transceiver, 5)

    for _i in range(4):
        message = bytes.fromhex("A501000068010000CA2F")
        serial.fake_receive(message)

    # If this does not throw an exception, then we have succeeded
    persevering_receiver.process_in(max_packets=4)


def test__process_in__raises_exception_for_five_parse_errors():
    """
    Tests if process_in does not raises an exception for the 5th message that
    fails to parse.
    """

    # Given handler where parse() crashes, fake serial and transceiver and persevering receiver
    config = TransceiverConfiguration(100)
    handler = CrashingHandler()
    serial = FakeSerial()
    transceiver = Transceiver(config, [handler], serial, lambda: FakeTimestamp(123))
    persevering_receiver = PerseveringReceiver(transceiver, 5)

    for _i in range(5):
        message = bytes.fromhex("A501000068010000CA2F")
        serial.fake_receive(message)

    # When process_in runs for the fifth time, it should throw an exception
    with pytest.raises(Exception) as error_info:
        persevering_receiver.process_in(max_packets=5)

    # Assure that the error message is related to 5 messages being failed to parse
    assert str(error_info.value) == "Too many messages failed to parse."


def test__process_in__raises_exception_for_any_other_error():
    """
    Tests if process_in raises an exception when another error besides MessageParseUnhandledError
    occurs
    """

    # Given handler where handle() crashes, fake serial and transceiver and persevering receiver
    config = TransceiverConfiguration(100)
    handler = ErrorHandler()
    serial = FakeSerial()
    transceiver = Transceiver(config, [handler], serial, lambda: FakeTimestamp(123))
    persevering_receiver = PerseveringReceiver(transceiver, 5)

    message = bytes.fromhex("A501000068010000CA2F")
    serial.fake_receive(message)

    # When process_in runs, it should throw an exception related to the handler's handle
    # method failing to execute.
    with pytest.raises(Exception) as error_info:
        persevering_receiver.process_in(max_packets=1)

    # Assure that the error message is related to the handle method failing
    assert str(error_info.value) == "Is not a MessageParseUnhandledError."
