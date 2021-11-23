"""
Frame definitions specific to Project Otto.

Example::

    class CameraRelative(Frame):
        pass
"""
from project_otto.spatial import Frame


class ColorCameraFrame(Frame):
    """
    Frame of reference: the color camera lens on the Realsense.
    """

    pass


class WorldFrame(Frame):
    """
    Frame of reference: the world/odometry frame of the robot.
    """

    pass


class TurretFrame(Frame):
    """
    Frame of reference: the turret frame of the robot.
    """

    pass
