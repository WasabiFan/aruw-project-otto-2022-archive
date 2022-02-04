"""
Provides message handler classes to be used with UART.

These handler classes accept message classes and processes the data they contain.
"""

from ._odometry_message_handler import OdometryMessageHandler

__all__ = ["OdometryMessageHandler"]
