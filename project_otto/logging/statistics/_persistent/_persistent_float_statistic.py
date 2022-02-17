from sqlite3.dbapi2 import Connection

from project_otto.timestamps import JetsonTimestamp

from .._float_statistic import FloatStatistic


class PersistentFloatStatistic(FloatStatistic):
    """
    Persistent implementation of FloatStatistic.

    Keeps track of statistics represented as floats by SQLite.

    Args:
        name: Name of statistic being measured
        float_statistics: Dictionary with all the float statistics
    """

    def __init__(self, name: str, conn: Connection):
        self._name: str = name
        self._conn: Connection = conn

    def add(self, num: float) -> None:
        """
        Adds `num` to the current statistic value.

        Args:
            num: Float value to add to the current statistic value
        """
        self.__insert_into_database(num, "ADD")

    def subtract(self, num: float) -> None:
        """
        Subtracts `num` from the current statistic value.

        Args:
            num : Float value to subtract from the current statistic value
        """
        self.__insert_into_database(num, "SUB")

    def __insert_into_database(self, num: float, operation: str) -> None:
        """
        Inserts data into sql database.

        Args:
            num: Float value to be inserted
            operation: Name of operation to be inserted
        """
        curr_time = JetsonTimestamp.get_current_time().time_microsecs
        data = [self._name, num, operation, curr_time]
        sub_sql: str = (
            "INSERT INTO float_statistics(property, value, operation,timestamp) VALUES(?, ?, ?, ?)"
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
