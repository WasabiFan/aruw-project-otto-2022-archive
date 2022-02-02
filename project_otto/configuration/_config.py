from dataclasses import dataclass

from project_otto.target_detector import DetectorConfiguration
from project_otto.target_tracker import TrackerConfiguration


@dataclass
class ApplicationConfiguration:
    """Top-level configuration for the system. Contains other configs as children."""

    tracker: TrackerConfiguration
    detector: DetectorConfiguration
