from dataclasses import dataclass


@dataclass
class DebugRendererConfiguration:
    """Configuration for the Debug Renderer."""

    top_down_pixels_per_meter: float = 100
