"""
A spatial data representation and transform library.

Provides data types for positions, vectors, and orientations in 3D space.

Every value is generic over the frame it's represented in. Transforms and other intra-frame
operations enforce correct frames of reference for every value involved.

Frames specific to Project Otto should *not* be included in this module; see the top-level "frames"
and "transform_providers" modules. "spatial" is designed to be application-agnostic.
"""

from ._frame import Frame
from ._orientation import Orientation
from ._position import Position
from ._vector import Vector

__all__ = ["Position", "Vector", "Orientation", "Frame"]
