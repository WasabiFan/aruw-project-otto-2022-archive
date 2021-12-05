from dataclasses import dataclass


@dataclass
class LogDirectorySelectorConfig:
    """
    Configuration for LogDirectorySelector.

    Args:
        root_dir: Root directory for saving logs
        prefix: Prefix for naming each log session directory.
    """

    root_dir: str
    prefix: str
