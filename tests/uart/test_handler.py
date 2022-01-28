from project_otto.time import Timestamp
from project_otto.uart import ReadableMessage, RxHandler


class FakeTimestamp(Timestamp["FakeTimestamp"]):
    @classmethod
    def get_fake_time(cls):
        seconds_from_epoch: float = 99 * 1000  # type: ignore
        return cls(int(seconds_from_epoch))


class MR(ReadableMessage):

    _type = 0x0001

    @classmethod
    def parse(cls, data: bytes) -> "MR":

        return cls()


class H(RxHandler[MR, FakeTimestamp]):

    _msg_cls = MR

    def handle(self, msg: MR, timestamp: FakeTimestamp):

        pass


def test__type__returns_correct_type():
    # When
    handler = H()

    # Then
    assert handler.type == 0x0001


def test__msg_class__returns_class_object():
    # When
    handler = H()

    # Then
    assert isinstance(MR(), handler.msg_class)
