from dataclasses import dataclass

from project_otto.data_logging import LogDirectorySelectorConfig, VideoDumperConfiguration
from project_otto.target_detector import DetectorConfiguration
from project_otto.target_tracker import TargetConfiguration, TrackerConfiguration
from project_otto.time import TimestampedHistoryBufferConfiguration
from project_otto.uart import SerialConfiguration
from project_otto.webserver import ServerConfiguration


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

    logging: LogDirectorySelectorConfig
    video_dumper: VideoDumperConfiguration

    mcb_comms: SerialConfiguration
    odometry_buffer: TimestampedHistoryBufferConfiguration
    tracker: TrackerConfiguration
    target_estimation: TargetConfiguration
    detector: DetectorConfiguration
    server: ServerConfiguration
