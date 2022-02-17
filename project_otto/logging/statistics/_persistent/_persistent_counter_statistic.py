from sqlite3.dbapi2 import Connection

from project_otto.timestamps import JetsonTimestamp

from .._counter_statistic import CounterStatistic


class PersistentCounterStatistic(CounterStatistic):
    """
    Persistent implementation of CounterStatistic.

    Implements Counterstatistic by SQLite.

    Args:
        name: Name of statistic being measured
        counter_statistics: Dictionary with all counter statistics
    """

    def __init__(self, name: str, conn: Connection):
        self._name: str = name
        self._conn: Connection = conn

    def add(self, num: int) -> None:
        """
        Adds `num` to the current statistic value.

        Args:
            num: Integer value to add to the current statistic value
        """
        self.__insert_into_database(num, "ADD")

    def subtract(self, num: int) -> None:
        """
        Subtracts `num` from the current statistic value.

        Args:
            num: Integer value to subtract from the current statistic value
        """
        self.__insert_into_database(num, "SUB")

    def __insert_into_database(self, num: int, operation: str) -> None:
        """
        Inserts data into sql database.

        Args:
            num: Integer value to be inserted
            operation: Name of operation to be inserted
        """
        curr_time = JetsonTimestamp.get_current_time().time_microsecs
        data = [self._name, num, operation, curr_time]
        sub_sql: str = (
            "INSERT INTO counter_statistics(property,value,operation,timestamp) VALUES(?, ?, ?, ?)"
        )
        _ = self._conn.execute(sub_sql, data)
        self._conn.commit()

    def get_name(self) -> str:
        """
        Returns the name of the statistic.

        Returns:
            Returns the name of the statistic
        """
        return self._name
