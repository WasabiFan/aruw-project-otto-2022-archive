from dataclasses import dataclass

from project_otto.target_detector import DetectorConfiguration


@dataclass
class ApplicationConfiguration:
    """Top-level configuration for the system. Contains other configs as children."""

    detector: DetectorConfiguration
