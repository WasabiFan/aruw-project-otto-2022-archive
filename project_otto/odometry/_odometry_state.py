"""Odometry data type."""
from dataclasses import dataclass

from project_otto.frames import (
    TurretBaseReferencePointFrame,
    TurretYawReferencePointFrame,
    WorldFrame,
)
from project_otto.spatial import Orientation, Position
from project_otto.timestamps import OdometryTimestamp


@dataclass
class ChassisOdometryState:
    """
    Odometry data for robot chassis.
    """

    position: Position[WorldFrame]
    orientation: Orientation[WorldFrame]
    timestamp: OdometryTimestamp


@dataclass
class TurretOdometryState:
    """
    Odometry data for a turret.
    """

    pitch: Orientation[TurretYawReferencePointFrame]
    yaw: Orientation[TurretBaseReferencePointFrame]
    timestamp: OdometryTimestamp
