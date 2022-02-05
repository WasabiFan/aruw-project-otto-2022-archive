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

from project_otto.frames import ColorCameraFrame, TurretFrame, WorldFrame
from project_otto.odometry import OdometryState
from project_otto.spatial import Orientation, Position, Transform


class ApplicationTransformProvider:
    """
    The main transform provider for the application.

    This class has various properties which return the specified transforms.
    """

    @property
    def camera_frame_to_world_frame_transform(
        self,
    ) -> Transform[ColorCameraFrame, WorldFrame]:
        """
        Constructs and returns a Transform from camera to world frame.

        Returns:
            A Transform from camera to world frame.
        """
        source_position: Position[ColorCameraFrame] = Position(
            1, 2, 3
        )  # hardcoded values to change later
        source_orientation: Orientation[ColorCameraFrame] = Orientation(
            1, 2, 3, 4
        )  # hardcoded values to change later
        camera_frame_to_world_transform: Transform[ColorCameraFrame, WorldFrame] = Transform(
            source_position, source_orientation, ColorCameraFrame, WorldFrame
        )
        return camera_frame_to_world_transform

    @property
    def turret_frame_to_camera_transform(self) -> Transform[TurretFrame, ColorCameraFrame]:
        """
        Constructs and returns a Transform from turrent to camera frame.

        Returns:
            A Transform from turrent to camera frame.
        """
        source_position: Position[TurretFrame] = Position(
            1, 2, 3
        )  # hardcoded values to change later
        source_orientation: Orientation[TurretFrame] = Orientation(
            1, 2, 3, 4
        )  # hardcoded values to change later
        turret_frame_to_camera_transform: Transform[TurretFrame, ColorCameraFrame] = Transform(
            source_position, source_orientation, TurretFrame, ColorCameraFrame
        )
        return turret_frame_to_camera_transform

    @property
    def world_frame_to_turret_transform(self) -> Transform[WorldFrame, TurretFrame]:
        """
        Constructs and returns a Transform from world to camera frame.

        Returns:
            A Transform from world to camera frame.
        """
        source_position: Position[WorldFrame] = Position(
            1, 2, 3
        )  # hardcoded values to change later
        source_orientation: Orientation[WorldFrame] = Orientation(
            1, 2, 3, 4
        )  # hardcoded values to change later
        world_frame_to_turret_transform: Transform[WorldFrame, TurretFrame] = Transform(
            source_position, source_orientation, WorldFrame, TurretFrame
        )
        return world_frame_to_turret_transform

    def use_odometry_state_world_frame_to_turrent_transform(
        self, odometry_data: OdometryState
    ) -> Transform[WorldFrame, TurretFrame]:
        """
        Constructs and returns a Transform from world to turret frame using the given odemetry data.

        Args:
            odometry_data: Data to use for the transform.
        Returns:
            A Transform from world to turret frame.
        """
        world_frame_to_turret_transform: Transform[WorldFrame, TurretFrame] = Transform(
            odometry_data.position, odometry_data.orientation, WorldFrame, TurretFrame
        )
        return world_frame_to_turret_transform


class CameraFrameToWorldFrameTransformProvider(Protocol):
    """Provide a Transform from the camera frame to the world frame."""

    @property
    def camera_frame_to_world_frame_transform(
        self,
    ) -> Transform[ColorCameraFrame, WorldFrame]:
        """
        Returns a camera frame to world frame Transform.

        Returns:
            A Transform from camera frame to world frame.
        """
        ...


class TurrentFrametoCameraFrame(Protocol):
    """
    Interface for turret frame to camera frame transform provider.
    """

    @property
    def turret_frame_to_camera_transform(self) -> Transform[TurretFrame, ColorCameraFrame]:
        """
        Returns a turret frame to camera frame Transform.

        Returns:
            A Transform from turret frame to camera frame.
        """
        ...


class WorldFrametoTurretFrame(Protocol):
    """
    Interface for world frame to turret frame transform provider.
    """

    @property
    def world_frame_to_turret_transform(self) -> Transform[WorldFrame, TurretFrame]:
        """
        Returns a world frame to turret frame Transform.

        Returns:
            A Transform from world frame to turret frame.
        """
        ...

    def use_odometry_state_world_frame_to_turrent_transform(
        self, odometry_data: OdometryState
    ) -> Transform[WorldFrame, TurretFrame]:
        """
        Returns a world frame to turret frame Transform using given odometry data.

        Args:
            odometry_data: Data to use for the Transform.
        Returns:
            A Transform from world frame to turret frame using odometry_data.
        """
        ...
