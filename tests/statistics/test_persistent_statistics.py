from sqlite3 import connect
from sqlite3.dbapi2 import Connection
from tempfile import TemporaryDirectory
from typing import Any, List

from pytest import approx, raises

from project_otto.logging.statistics import (
    CounterStatistic,
    FloatStatistic,
    PersistentStatisticsStore,
    StatisticsStore,
)

temp_dir = TemporaryDirectory()
temp_dir.name = "temp"
root_path: str = "temp" + "/" + "test_logs"
db_prefix: str = "test"


class DBPath:
    def __init__(self):
        self.db_num = 1

    def get_db_path(self):
        self.db_num += 1
        return root_path + "/" + db_prefix + "_" + str(self.db_num) + ".db"


path_to_db = DBPath()


def get_last_entry(db_path: str, table_name: str) -> List[Any]:
    last_entry_sql = f"""SELECT * FROM {table_name}
                                ORDER BY id DESC
                                LIMIT 1"""
    connection: Connection = connect(db_path)
    curr = connection.cursor()
    data = curr.execute(last_entry_sql)
    return data.fetchall()


def test__init__persistent_statistics_store():
    # Given
    store: StatisticsStore = PersistentStatisticsStore(root_path, db_prefix)

    # Then
    store.close_connection()


def test__add__counter_statistic():
    # Given
    store: StatisticsStore = PersistentStatisticsStore(root_path, db_prefix)
    counter_statistic: CounterStatistic = store.register_new_counter_statistic("testInt1")

    # When
    counter_statistic.add(100)

    # Then
    data = get_last_entry(path_to_db.get_db_path(), "counter_statistics")
    row = data[0][1:4]
    assert row == ("testInt1", 100, "ADD")
    store.close_connection()


def test__subtract__counter_statistic():
    # Given
    store: StatisticsStore = PersistentStatisticsStore(root_path, db_prefix)
    counter_statistic: CounterStatistic = store.register_new_counter_statistic("testInt2")

    # When
    counter_statistic.subtract(100)

    # Then
    data = get_last_entry(path_to_db.get_db_path(), "counter_statistics")
    row = data[0][1:4]
    assert row == ("testInt2", 100, "SUB")
    store.close_connection()


def test__add__float_statistic():
    # Given
    store: StatisticsStore = PersistentStatisticsStore(root_path, db_prefix)
    float_statistic: FloatStatistic = store.register_new_float_statistic("testFloat1")

    # When
    float_statistic.add(100.0)

    # Then
    data = get_last_entry(path_to_db.get_db_path(), "float_statistics")
    row = data[0][1:4]
    assert row == ("testFloat1", approx(100.0), "ADD")
    store.close_connection()


def test__subtract__float_statistic():
    # Given
    store: StatisticsStore = PersistentStatisticsStore(root_path, db_prefix)

    # When
    float_statistic: FloatStatistic = store.register_new_float_statistic("testFloat2")
    float_statistic.subtract(100.0)

    # Then
    data = get_last_entry(path_to_db.get_db_path(), "float_statistics")
    row = data[0][1:4]
    assert row == ("testFloat2", approx(100.0), "SUB")
    store.close_connection()


def test__register_new_counter_statistic__duplicate_counter_statistic_raises_exception():
    # Given
    store: StatisticsStore = PersistentStatisticsStore(root_path, db_prefix)

    # When
    _ = store.register_new_counter_statistic("testInt3")

    # Then
    with raises(Exception) as excinfo:
        _ = store.register_new_counter_statistic("testInt3")
    assert 'Counter statistic with name "testInt3" already registered' == str(excinfo.value)
    store.close_connection()


def test__register_new_float_statistic__duplicate_float_statistic_raises_exception():
    # Given
    store: StatisticsStore = PersistentStatisticsStore(root_path, db_prefix)

    # When
    _ = store.register_new_float_statistic("testFloat3")

    # Then
    with raises(Exception) as excinfo:
        _ = store.register_new_float_statistic("testFloat3")
    assert 'Float statistic with name "testFloat3" already registered' == str(excinfo.value)
    store.close_connection()


def test__register_same_float_and_counter_statistics__statistics_registered_successfully():
    # Given
    store: StatisticsStore = PersistentStatisticsStore(root_path, db_prefix)

    # Then
    _ = store.register_new_counter_statistic("dupStatistic1")
    _ = store.register_new_float_statistic("dupStatistic1")
    _ = store.register_new_float_statistic("dupStatistic2")
    _ = store.register_new_counter_statistic("dupStatistic2")
    store.close_connection()
    temp_dir.cleanup()
