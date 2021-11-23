"""
Provides message classes to be used with UART.

These message classes serialize data into byte strings to be sent to the MCB.
"""

from ._auto_aim_target_update_message import AutoAimTargetUpdateMessage
from ._odometry_message import OdometryMessage

__all__ = ["AutoAimTargetUpdateMessage", "OdometryMessage"]
