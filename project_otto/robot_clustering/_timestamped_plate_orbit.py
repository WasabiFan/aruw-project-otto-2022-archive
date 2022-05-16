from dataclasses import dataclass

from project_otto.frames import WorldFrame
from project_otto.timestamps import JetsonTimestamp

from ._plate_orbit import PlateOrbit


@dataclass(frozen=True)
class TimestampedPlateOrbit:
    """
    Represents a timestamp, plate orbit pair.
    """

    timestamp: JetsonTimestamp
    orbit: PlateOrbit[WorldFrame]
