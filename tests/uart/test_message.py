from project_otto.uart import Message, ReadableMessage, SerializableMessage


class M1(Message):
    @staticmethod
    def get_type_id():
        return 0x0001


class M2(Message):
    @staticmethod
    def get_type_id():
        return 0x0002

    def __init__(self, val: bytes):
        self.val: bytes = val


class M2S(M2, SerializableMessage):
    def serialize(self) -> bytes:

        return self.val


class M2R(M2, ReadableMessage):
    @classmethod
    def parse(cls, data: bytes):

        return cls(data)


class M3S(SerializableMessage):
    @staticmethod
    def get_type_id():
        return 0x0003

    def serialize(self) -> bytes:
        return b"\x00"


def test__message__type_correct():
    # Given
    msg = M1()

    # Then
    assert msg.get_type_id() == 0x0001


def test__serialize_parse__correct():
    # Given
    send_msg = M2S(b"\xff")

    # When
    receive_msg = M2R.parse(send_msg.serialize())

    # Then
    assert receive_msg.val == b"\xff"
