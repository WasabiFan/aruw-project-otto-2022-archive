import os
from dataclasses import dataclass

from project_otto.data_logging.message_store import MessageStore, PersistentMessageStore
from project_otto.timestamps import JetsonTimestamp
from project_otto.uart import ReadableMessage
from tests._test_utils.sqlite import get_last_entries, get_last_entry

TEST_DB_FILE_NAME = "test_db.db"
MESSAGES_TABLE_NAME = "received_host_message_log"


@dataclass
class DummyClass:
    number: int


@dataclass
class Message1(ReadableMessage):
    a_float: float
    a_string: str
    an_int: int
    a_class: DummyClass

    @staticmethod
    def get_type_id() -> int:
        return 0x5000

    @classmethod
    def parse(cls, data: bytes) -> "Message1":
        raise NotImplementedError


@dataclass
class Message2(ReadableMessage):
    foo: int

    @staticmethod
    def get_type_id() -> int:
        return 0x5001

    @classmethod
    def parse(cls, data: bytes) -> "Message2":
        raise NotImplementedError


def test__init__persistent_message_store(tmp_path: str):
    # Given
    db_path = os.path.join(tmp_path, TEST_DB_FILE_NAME)
    store: MessageStore = PersistentMessageStore(db_path)

    # Then
    store.close_connection()


def test__store_message__single_row_is_correct(tmp_path: str):
    # Given
    db_path = os.path.join(tmp_path, TEST_DB_FILE_NAME)
    store = PersistentMessageStore(db_path)

    receipt_timestamp = JetsonTimestamp(44)
    message = Message1(5.5, "something", 23, DummyClass(123))

    # When
    with store:
        store.store_message(message, receipt_timestamp)

    # Then
    row = get_last_entry(db_path, MESSAGES_TABLE_NAME)
    assert row == (
        1,
        44,
        0x5000,
        '{"a_float": 5.5, "a_string": "something", "an_int": 23, "a_class": {"number": 123}}',
    )


def test__store_message__multiple_rows_are_correct(tmp_path: str):
    # Given
    db_path = os.path.join(tmp_path, TEST_DB_FILE_NAME)
    store = PersistentMessageStore(db_path)

    receipt_timestamp1 = JetsonTimestamp(44)
    message1 = Message2(99)

    receipt_timestamp2 = JetsonTimestamp(45)
    message2 = Message1(5.5, "something", 23, DummyClass(123))

    receipt_timestamp3 = JetsonTimestamp(46)
    message3 = Message2(44)

    # When
    with store:
        store.store_message(message1, receipt_timestamp1)
        store.store_message(message2, receipt_timestamp2)
        store.store_message(message3, receipt_timestamp3)

    # Then
    row1, row2, row3 = get_last_entries(db_path, MESSAGES_TABLE_NAME, 3)
    assert row1 == (1, 44, 0x5001, '{"foo": 99}')  # noqa
    assert row2 == (
        2,
        45,
        0x5000,
        '{"a_float": 5.5, "a_string": "something", "an_int": 23, "a_class": {"number": 123}}',
    )
    assert row3 == (3, 46, 0x5001, '{"foo": 44}')  # noqa
