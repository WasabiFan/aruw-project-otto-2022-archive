import os
from sqlite3 import connect
from sqlite3.dbapi2 import Connection
from typing import Any, List

from pytest import approx, raises

from project_otto.data_logging.statistics import PersistentStatisticsStore
from project_otto.timestamps import Timestamp

TEST_DB_FILE_NAME = "test_db.db"


class DummyTimestamp(Timestamp["DummyTimestamp"]):
    pass


def get_last_entries(db_path: str, table_name: str, num_entries: int) -> List[List[Any]]:
    last_entry_sql = f"""SELECT * FROM {table_name}
                                ORDER BY id DESC
                                LIMIT {num_entries}"""
    connection: Connection = connect(db_path)
    curr = connection.cursor()
    data = curr.execute(last_entry_sql)

    results = data.fetchall()

    assert len(results) == num_entries
    return results


def get_last_entry(db_path: str, table_name: str) -> List[Any]:
    results = get_last_entries(db_path, table_name, num_entries=1)

    assert len(results) == 1
    return results[0]


def test__init__persistent_statistics_store(tmp_path: str):
    # Given
    db_path = os.path.join(tmp_path, TEST_DB_FILE_NAME)

    # When
    store = PersistentStatisticsStore(db_path, get_current_timestamp=lambda: DummyTimestamp(0))

    # Then
    assert os.path.isfile(db_path)
    # closing should not throw error
    store.close_connection()


def test__init__reopens_existing_database(tmp_path: str):
    # Given
    db_path = os.path.join(tmp_path, TEST_DB_FILE_NAME)
    store1 = PersistentStatisticsStore(db_path, get_current_timestamp=lambda: DummyTimestamp(0))
    with store1:
        _ = store1.register_new_counter_statistic("testStatistic1")

    # When
    store2 = PersistentStatisticsStore(db_path, get_current_timestamp=lambda: DummyTimestamp(0))
    with store2:
        _ = store2.register_new_counter_statistic("testStatistic2")

    # Then
    registry_entries = get_last_entries(db_path, "statistics_registry", num_entries=2)
    assert set(registry_entries) == {
        ("testStatistic1", "int"),
        ("testStatistic2", "int"),
    }


def test__init__raises_error_when_partial_path_doesnt_exist(tmp_path: str):
    # Given
    db_path = os.path.join(tmp_path, "this_does_not_exist", TEST_DB_FILE_NAME)

    # When
    with raises(Exception) as excinfo:
        _ = PersistentStatisticsStore(db_path, get_current_timestamp=lambda: DummyTimestamp(0))

    # Then
    expected_message = (
        f"Failed to connect to statistics database file at path {db_path}. Verify that the "
        "directory exists and that any file of the same name is a valid statistics store file."
    )
    assert str(excinfo.value) == expected_message


def test__counter_statistic__add_logs_appropriate_entry(tmp_path: str):
    # Given
    db_path = os.path.join(tmp_path, TEST_DB_FILE_NAME)
    time_usecs = 42
    store = PersistentStatisticsStore(
        db_path, get_current_timestamp=lambda: DummyTimestamp(time_usecs)
    )

    with store:
        # When
        counter_statistic = store.register_new_counter_statistic("testInt1")
        counter_statistic.add(100)

    # Then
    row = get_last_entry(db_path, "counter_statistics")
    assert row == (1, "testInt1", 100, "ADD", time_usecs)


def test__counter_statistic__subtract_logs_appropriate_entry(tmp_path: str):
    # Given
    db_path = os.path.join(tmp_path, TEST_DB_FILE_NAME)
    time_usecs = 42
    store = PersistentStatisticsStore(
        db_path, get_current_timestamp=lambda: DummyTimestamp(time_usecs)
    )

    with store:
        # When
        counter_statistic = store.register_new_counter_statistic("testInt2")
        counter_statistic.subtract(100)

    # Then
    row = get_last_entry(db_path, "counter_statistics")
    assert row == (1, "testInt2", 100, "SUB", time_usecs)


def test__float_statistic__add_logs_appropriate_entry(tmp_path: str):
    # Given
    db_path = os.path.join(tmp_path, TEST_DB_FILE_NAME)
    time_usecs = 42
    store = PersistentStatisticsStore(
        db_path, get_current_timestamp=lambda: DummyTimestamp(time_usecs)
    )

    # When
    with store:
        float_statistic = store.register_new_float_statistic("testFloat1")
        float_statistic.add(100.0)

    # Then
    row = get_last_entry(db_path, "float_statistics")
    assert row == (1, "testFloat1", approx(100.0), "ADD", time_usecs)


def test__float_statistic__subtract_logs_appropriate_entry(tmp_path: str):
    # Given
    db_path = os.path.join(tmp_path, TEST_DB_FILE_NAME)
    time_usecs = 42
    store = PersistentStatisticsStore(
        db_path, get_current_timestamp=lambda: DummyTimestamp(time_usecs)
    )

    with store:
        # When
        float_statistic = store.register_new_float_statistic("testFloat2")
        float_statistic.subtract(100.0)

    # Then
    row = get_last_entry(db_path, "float_statistics")
    assert row == (1, "testFloat2", approx(100.0), "SUB", time_usecs)


def test__register_new_counter_statistic__duplicate_counter_statistic_raises_exception(
    tmp_path: str,
):
    # Given
    db_path = os.path.join(tmp_path, TEST_DB_FILE_NAME)
    store = PersistentStatisticsStore(db_path, get_current_timestamp=lambda: DummyTimestamp(0))

    # When
    with store:
        _ = store.register_new_counter_statistic("testInt3")

        # Then
        with raises(Exception) as excinfo:
            _ = store.register_new_counter_statistic("testInt3")
        assert 'Counter statistic with name "testInt3" already registered' == str(excinfo.value)


def test__register_new_float_statistic__duplicate_float_statistic_raises_exception(tmp_path: str):
    # Given
    db_path = os.path.join(tmp_path, TEST_DB_FILE_NAME)
    store = PersistentStatisticsStore(db_path, get_current_timestamp=lambda: DummyTimestamp(0))

    with store:
        # When
        _ = store.register_new_float_statistic("testFloat3")

        # Then
        with raises(Exception) as excinfo:
            _ = store.register_new_float_statistic("testFloat3")
        assert 'Float statistic with name "testFloat3" already registered' == str(excinfo.value)


def test__statistics_store__registered_statistic_appears_in_registry(
    tmp_path: str,
):
    # Given
    db_path = os.path.join(tmp_path, TEST_DB_FILE_NAME)
    time_usecs = 42
    store = PersistentStatisticsStore(
        db_path, get_current_timestamp=lambda: DummyTimestamp(time_usecs)
    )

    with store:
        # When
        _ = store.register_new_counter_statistic("testCounterStat")
        _ = store.register_new_float_statistic("testFloatStat")

    # Then
    registry_entries = get_last_entries(db_path, "statistics_registry", num_entries=2)
    assert set(registry_entries) == {
        ("testCounterStat", "int"),
        ("testFloatStat", "float"),
    }


def test__statistics_store__duplicate_names_of_different_types_registered_successfully(
    tmp_path: str,
):
    # Given
    db_path = os.path.join(tmp_path, TEST_DB_FILE_NAME)
    time_usecs = 42
    store = PersistentStatisticsStore(
        db_path, get_current_timestamp=lambda: DummyTimestamp(time_usecs)
    )

    with store:
        # When
        _ = store.register_new_counter_statistic("dupStatistic1")
        _ = store.register_new_float_statistic("dupStatistic1")
        _ = store.register_new_float_statistic("dupStatistic2")
        _ = store.register_new_counter_statistic("dupStatistic2")

    # Then
    registry_entries = get_last_entries(db_path, "statistics_registry", num_entries=4)
    assert set(registry_entries) == {
        ("dupStatistic1", "int"),
        ("dupStatistic1", "float"),
        ("dupStatistic2", "int"),
        ("dupStatistic2", "float"),
    }
