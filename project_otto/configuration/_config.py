from dataclasses import dataclass

from project_otto.data_logging import LogDirectorySelectorConfig, VideoDumperConfiguration
from project_otto.target_detector import DetectorConfiguration, TargetPruneConfiguration
from project_otto.target_tracker import TargetConfiguration, TrackerConfiguration
from project_otto.time import TimestampedHistoryBufferConfiguration
from project_otto.uart import SerialConfiguration
from project_otto.webserver import ServerConfiguration


@dataclass
class CoreConfiguration:
    """
    Configuration for the overall system and main loop, not specific to any one subsystem.
    """

    fps_log_interval_secs: float = 20
    fps_log_low_fps_threshold: float = 30


@dataclass
class ApplicationConfiguration:
    """
    Top-level configuration for the system. Contains other configs as children.

    Args:
        mcb_comms: Configuration for a UART serial link communicating with the host processor (MCB)
        odometry_buffer:
            Configuration for the :class:`TimestampedHistoryBuffer` used to store odometry.

            Entries must exist in the buffer long enough for any frame captured by the RealSense
            around that point in time to have made it to the Jetson and begun processing.
        tracker: configuration for the target tracker
        detector: configuration for the target detector
    """

    # Meta
    logging: LogDirectorySelectorConfig
    video_dumper: VideoDumperConfiguration
    mcb_comms: SerialConfiguration
    core: CoreConfiguration
    server: ServerConfiguration

    # "frontend"
    odometry_buffer: TimestampedHistoryBufferConfiguration
    detector: DetectorConfiguration
    plate_filtering: TargetPruneConfiguration

    # "backend"
    tracker: TrackerConfiguration
    target_estimation: TargetConfiguration
