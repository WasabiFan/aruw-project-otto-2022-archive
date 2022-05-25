"""
This library stores the code necessary to construct the representation of a "Turret".

Functions exist to initalize cameras and their corresponding cameras, and the :class:`Turret` class
contains support to update itself based on incoming sensor data.
"""
from ._turret import Turret, TurretId, TurretUpdateResult
from ._turret_initializer import init_cameras, init_turrets

__all__ = [
    "init_turrets",
    "init_cameras",
    "TurretId",
    "Turret",
    "TurretUpdateResult",
]
