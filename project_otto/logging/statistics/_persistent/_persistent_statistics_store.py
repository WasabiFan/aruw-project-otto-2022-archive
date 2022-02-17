from sqlite3 import connect
from sqlite3.dbapi2 import Connection, IntegrityError

from project_otto.logging import LogDirectorySelector, LogDirectorySelectorConfig

from .._counter_statistic import CounterStatistic
from .._float_statistic import FloatStatistic
from .._statistics_store import StatisticsStore
from ._persistent_counter_statistic import PersistentCounterStatistic
from ._persistent_float_statistic import PersistentFloatStatistic


class PersistentStatisticsStore(StatisticsStore):
    """
    Statistics store on disk by SQLite.

    Implements StatisticsStore that will be stored on disk by SQLite
    """

    def __init__(self, root_path: str, log_prefix: str):
        """
        Initializes store with a given root directory path and log prefix.

        Each time a new statistics store is initialized it will create a new
        root directory with database log prefixes as specified in
        project_otto.logging.LogDirectorySelector.

        Args:
            root_path: Root path of directory for log files
            log_prefix: Prefix for each log (database)
        """
        log_config: LogDirectorySelectorConfig = LogDirectorySelectorConfig(root_path, log_prefix)
        log_directory: LogDirectorySelector = LogDirectorySelector(log_config)
        log_directory.create_root_save_dir()
        path = log_directory.get_save_dir_path()
        self._db_connection: Connection = connect(path + ".db")
        _ = self._db_connection.execute(
            """CREATE TABLE IF NOT EXISTS counter_statistics(
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            property TEXT,
                            value INTEGER,
                            operation TEXT,
                            timestamp INTEGER
                            )"""
        )
        _ = self._db_connection.execute(
            """CREATE TABLE IF NOT EXISTS float_statistics(
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            property TEXT,
                            value FLOAT,
                            operation TEXT,
                            timestamp INTEGER
                            )"""
        )
        _ = self._db_connection.execute(
            """CREATE TABLE IF NOT EXISTS statistics_registry(
                            id STRING NOT NULL,
                            type BOOLEAN NOT NULL,
                            PRIMARY KEY(id, type)
                            )"""
        )
        # _ = self._db_connection.execute(
        #     """CREATE INDEX IF NOT EXISTS
        #     counter_statistics_index ON counter_statistics(id, property)"""
        # )
        # _ = self._db_connection.execute(
        #     """CREATE INDEX IF NOT EXISTS
        #     float_statistics_index ON float_statistics(id, property)"""
        # )
        self._db_connection.commit()

    def close_connection(self) -> None:
        """
        Closes connection to database.

        Closes connection to database and should be called at end of task/process.
        """
        self._db_connection.close()

    def register_new_counter_statistic(self, name: str) -> CounterStatistic:
        """
        Registers a new counter statistic in the StatisticsStore.

        Args:
            name: Name of new statistic to be registered
            (raises an exception if name already registered)
        Returns:
            Returns a CounterStatstic
        """
        params = [name, "int"]
        try:
            _ = self._db_connection.execute(
                """INSERT INTO statistics_registry(id, type) VALUES(?,?)""", params
            )
        except IntegrityError:
            raise ValueError(f'Counter statistic with name "{name}" already registered')
        self._db_connection.commit()
        return PersistentCounterStatistic(name, self._db_connection)

    def register_new_float_statistic(self, name: str) -> FloatStatistic:
        """
        Registers a new float statistic in the StatisticsStore.

        Args:
            name: Name of new statistic to be registered.
            (raises an exception if name already registered)
        Returns:
            Returns a FloatStatistic
        """
        params = [name, "float"]
        try:
            _ = self._db_connection.execute(
                """INSERT INTO statistics_registry(id, type) VALUES(?,?)""", params
            )
        except IntegrityError:
            raise ValueError(f'Float statistic with name "{name}" already registered')
        self._db_connection.commit()
        return PersistentFloatStatistic(name, self._db_connection)
