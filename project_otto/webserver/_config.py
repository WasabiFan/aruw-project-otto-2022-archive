from dataclasses import dataclass


@dataclass
class ServerConfiguration:
    """Configuration for the webserver."""

    port: int
    stream_fps: int
    jpeg_quality: int
    timeout: float
