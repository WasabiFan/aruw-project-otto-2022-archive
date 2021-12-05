"""
VideoDumper takes frames and saves them into 30-second video chunks.
"""

from ._log_directory_selector import LogDirectorySelector
from ._log_directory_selector_config import LogDirectorySelectorConfig
from .video_dumper._disk_video_dumper import DiskVideoDumper
from .video_dumper._video_dumper import VideoDumper
from .video_dumper._video_dumper_configuration import VideoDumperConfiguration

__all__ = [
    "VideoDumper",
    "VideoDumperConfiguration",
    "DiskVideoDumper",
    "LogDirectorySelector",
    "LogDirectorySelectorConfig",
]
