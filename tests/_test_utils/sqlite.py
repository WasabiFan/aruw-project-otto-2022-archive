from sqlite3 import connect
from sqlite3.dbapi2 import Connection
from typing import Any, List


def get_last_entries(db_path: str, table_name: str, num_entries: int) -> List[List[Any]]:
    last_entry_sql = f"""SELECT * FROM {table_name}
                                ORDER BY id ASC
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
