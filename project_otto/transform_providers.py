"""
"transform provider" types specific to commonly used transforms in Project Otto.

A "transform provider" describes an interface by which an object can "provide" -- i.e., store and
return -- a Transform object between two well-known frames.

Transform providers should be Python "Protocol" implementations. They should be named according to
the specific transformation (parent -> child relationship) they provide, and have a property named
accordingly.

We will later define a class actually implementing all transform protocols. Tests use their own
classes implementing only the Protocols which are relevant to the test domain, while the real robot
deployment will use a combined provider implementing all needed transforms.

Example::

    from typing import Protocol

    from project_otto.frames import CameraRelative, WorldRelative
    from project_otto.spatial import Transform

    class CameraRelativeToWorldRelativeTransformProvider(Protocol):
        @property
        def camera_relative_to_world_relative_transform(
            self,
        ) -> Transform[CameraRelative, WorldRelative]:
            ...
"""

from typing import Protocol

from project_otto.frames import ColorCameraFrame, WorldFrame
from project_otto.spatial import Transform


class CameraRelativeToWorldRelativeTransformProvider(Protocol):
    """Provide a transform from the camera frame to the world frame."""

    @property
    def camera_relative_to_world_relative_transform(
        self,
    ) -> Transform[ColorCameraFrame, WorldFrame]:
        """Returns a transform from camera frame to world frame."""
        ...
