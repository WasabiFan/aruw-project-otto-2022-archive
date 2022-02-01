from pytest import raises, warns

from project_otto.time import Timestamp
from project_otto.uart import (
    AbstractSerial,
    ReadableMessage,
    RxHandler,
    SerializableMessage,
    Transceiver,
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


class FakeTimestamp(Timestamp["FakeTimestamp"]):
    @classmethod
    def get_fake_time(cls):
        seconds_from_epoch: float = 99 * 1000  # type: ignore
        return cls(int(seconds_from_epoch))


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
    num_correct_msgs_received = 0

    def handle(self, msg: M1R, timestamp: FakeTimestamp):

        if msg.data == b"\x00":
            self.num_correct_msgs_received += 1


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
    num_correct_msgs_received = 0

    def handle(self, msg: M2R, timestamp: FakeTimestamp):

        if msg.data == b"\xff":
            self.num_correct_msgs_received += 1


def test__send__correct_time():
    # Given
    msg = M1S()
    serial = FakeSerial()
    uart = Transceiver([], serial, FakeTimestamp.get_fake_time)

    # When
    uart.send(msg)
    sent_time = FakeTimestamp.get_fake_time()

    # Then
    print("hello")
    assert sent_time == uart.get_current_time()


def test__process_in__correct_time():
    # Given
    handler = H1()
    serial = FakeSerial()
    uart = Transceiver([handler], serial, FakeTimestamp.get_fake_time)
    received_bytes = bytes.fromhex("A501000068010000CA2F")
    serial.fake_receive(received_bytes)

    # When
    uart.process_in()

    # Then
    assert uart.get_current_time() == FakeTimestamp.get_fake_time()


def test__send__correct_msg():
    # Given
    msg = M1S()
    serial = FakeSerial()
    uart = Transceiver([], serial, FakeTimestamp.get_fake_time)
    expected_bytes = bytes.fromhex("A501000068010000CA2F")

    # When
    uart.send(msg)
    sent_bytes = bytes(serial.buffer_out)

    # Then
    assert sent_bytes == expected_bytes


def test__process_in__parses_msg():
    # Given
    handler = H1()
    serial = FakeSerial()
    uart = Transceiver([handler], serial, FakeTimestamp.get_fake_time)
    received_bytes = bytes.fromhex("A501000068010000CA2F")
    serial.fake_receive(received_bytes)

    # When
    uart.process_in()

    # Then
    assert handler.num_correct_msgs_received == 1


def test__process_in__ignores_bytes_before_header():
    # Given
    handler = H1()
    serial = FakeSerial()
    uart = Transceiver([handler], serial, FakeTimestamp.get_fake_time)
    received_bytes = bytes.fromhex("CA2FA501000068010000CA2F")
    serial.fake_receive(received_bytes)

    # When
    while uart.enough_to_read:
        uart.process_in()

    # Then
    assert handler.num_correct_msgs_received == 1


def test__process_in__reads_multiple_msgs():
    # Given
    handler = H1()
    serial = FakeSerial()
    uart = Transceiver([handler], serial, FakeTimestamp.get_fake_time)
    received_bytes = bytes.fromhex("A501000068010000CA2FA501000068010000CA2F")
    serial.fake_receive(received_bytes)

    # When
    while uart.enough_to_read:
        uart.process_in()

    # Then
    assert handler.num_correct_msgs_received == 2


def test__process_in__reads_cut_off_msg():
    # Given
    handler = H1()
    serial = FakeSerial()
    uart = Transceiver([handler], serial, FakeTimestamp.get_fake_time)
    msg_bytes = bytes.fromhex("A501000068010000CA2F")

    # When
    serial.fake_receive(msg_bytes[:4])
    uart.process_in()
    serial.fake_receive(msg_bytes[4:])
    uart.process_in()

    # Then
    assert handler.num_correct_msgs_received == 1


def test__process_in__rejects_invalid_crc8_msg():
    # Given
    handler = H1()
    serial = FakeSerial()
    uart = Transceiver([handler], serial, FakeTimestamp.get_fake_time)
    corrupted_bytes = bytes.fromhex("A501000067010000CA2F")
    serial.fake_receive(corrupted_bytes)

    # When
    uart.process_in()

    # Then
    assert handler.num_correct_msgs_received == 0


def test__process_in__rejects_invalid_crc16_msg():
    # Given
    handler = H1()
    serial = FakeSerial()
    uart = Transceiver([handler], serial, FakeTimestamp.get_fake_time)
    corrupted_bytes = bytes.fromhex("A501000068010000CA2E")
    serial.fake_receive(corrupted_bytes)

    # When
    uart.process_in()

    # Then
    assert handler.num_correct_msgs_received == 0


def test__process_in__multiple_handlers():
    # Given
    handler1, handler2 = H1(), H2()
    handlers = [handler1, handler2]
    serial = FakeSerial()
    uart = Transceiver(handlers, serial, FakeTimestamp.get_fake_time)
    msg1_bytes = bytes.fromhex("A501000068010000CA2F")
    msg2_bytes = bytes.fromhex("A5010000680200FFD6CF")
    serial.fake_receive(msg1_bytes)
    serial.fake_receive(msg2_bytes)

    # When
    while uart.enough_to_read:
        uart.process_in()

    # Then
    assert handler1.num_correct_msgs_received == 1
    assert handler2.num_correct_msgs_received == 1


def test__process_in__warns_if_cannot_find_matching_handler():

    serial = FakeSerial()
    uart = Transceiver([], serial, FakeTimestamp.get_fake_time)
    msg_bytes = bytes.fromhex("A501000068010000CA2F")
    serial.fake_receive(msg_bytes)

    # When
    with warns(RuntimeWarning) as warn_info:
        uart.process_in()

    # Then
    assert str(warn_info[0].message) == "No handler for message of type 1, data b'\\x00'."


def test__init__raises_error_on_handler_type_collision():
    # Given
    handler1, handler2 = H1(), H1()
    serial = FakeSerial()

    # When
    with raises(ValueError) as exc_info:
        _ = Transceiver([handler1, handler2], serial, FakeTimestamp.get_fake_time)

    # Then
    assert str(exc_info.value) == "Given handlers H1 and H1 share a msg type 1."
