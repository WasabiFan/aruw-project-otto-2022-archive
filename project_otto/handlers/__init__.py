"""
Provides message handler classes to be used with UART.

These handler classes accept message classes and processes the data they contain.
"""

from ._odometry_message_handler import OdometryMessageHandler
from ._select_new_target_message_handler import SelectNewTargetMessageHandler

__all__ = ["OdometryMessageHandler", "SelectNewTargetMessageHandler"]
