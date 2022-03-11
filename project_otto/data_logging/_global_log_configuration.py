import logging
from typing import Any, Callable

from project_otto.time import Timestamp


def configure_global_logger(
    log_file_path: str,
    get_timestamp: Callable[[], Timestamp[Any]],
):
    """
    Configure "logging" module to log data to stdout and log to a text file.

    Args:
        log_file_path: file path to save logs to
        get_timestamp: a function returning the current local time
    """
    logging.basicConfig(
        level=logging.INFO,
        format=(
            "[%(levelname)s %(threadName)s %(jetson_time)d %(filename)s:%(lineno)d:%(funcName)s]"
            + " %(message)s"
        ),
        force=True,
        handlers=[logging.FileHandler(log_file_path), logging.StreamHandler()],
    )

    # From:
    # https://stackoverflow.com/questions/17558552/how-do-i-add-custom-field-to-python-log-format-string
    old_factory = logging.getLogRecordFactory()

    def record_factory(*args, **kwargs):  # type: ignore
        timestamp = get_timestamp().time_microsecs

        record = old_factory(*args, **kwargs)
        record.jetson_time = timestamp  # type: ignore
        return record

    logging.setLogRecordFactory(record_factory)
