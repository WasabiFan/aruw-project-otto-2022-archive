from project_otto.uart import ReadableMessage, RxHandler


class MR(ReadableMessage):

    _type = 0x0001

    @classmethod
    def parse(cls, data: bytes) -> "MR":

        return cls()


class H(RxHandler[MR]):

    _msg_cls = MR

    def handle(self, msg: MR):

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
