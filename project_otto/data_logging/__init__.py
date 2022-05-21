"""
Textual, visual and metadata logging for both forensics and record/replay.
"""

from ._global_log_configuration import configure_global_logger
from ._log_directory_selector import LogDirectorySelector
from ._log_directory_selector_config import LogDirectorySelectorConfig

# Cursed solution to pytest trying to import GObject introspection
try:
    from .video_dumper._hw_accel_video_dumper import HWAccelVideoDumper
except ImportError:
    pass
from .video_dumper._video_dumper import VideoDumper
from .video_dumper._video_dumper_configuration import VideoDumperConfiguration

__all__ = [
    "HWAccelVideoDumper",
    "LogDirectorySelector",
    "LogDirectorySelectorConfig",
    "VideoDumper",
    "VideoDumperConfiguration",
    "configure_global_logger",
]
