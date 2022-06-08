from dataclasses import dataclass

from project_otto.frames import (
    ChassisOdometryReferencePointFrame,
    ChassisOrientedTurretBaseFrame,
    ColorCameraFrame,
    LauncherFrame,
    TurretReferencePointFrame,
    TurretYawReferencePointFrame,
)
from project_otto.spatial import Position, Transform
from project_otto.target_selection import TurretAngleLimitsConfiguration


@dataclass
class RealsenseConfig:
    """
    Settings for the RealSense camera.

    Args:
        color_width: width of the color camera image, in pixels
        color_height: height of the color camera image, in pixels
        color_fps: desired frames-per-second of the color camera stream
        color_auto_exposure: boolean indicating whether auto-exposure should be enabled
        color_exposure: manual exposure setting of the color camera in underlying driver units
        color_brightness: brightness setting of the color camera in underlying driver units
        color_contrast: contrast setting of the color camera in underlying driver units
        color_gain: gain setting of the color camera in underlying driver units
        color_gamma: gamma setting of the color camera in underlying driver units
        color_saturation: saturation setting of the color camera in underlying driver units
        depth_width: width of the depth camera image, in pixels
        depth_height: height of the depth camera image, in pixels
        depth_fps: desired frames-per-second of the depth camera stream
    """

    color_width: int = 960
    color_height: int = 540
    color_fps: int = 60
    color_auto_exposure: bool = False
    color_exposure: int = 60
    color_brightness: int = 0
    color_contrast: int = 50
    color_gain: int = 128
    color_gamma: int = 500
    color_saturation: int = 64

    depth_width: int = 640
    depth_height: int = 360
    depth_fps: int = 60


@dataclass
class TurretGeometryConfiguration:
    """
    Options specifying how a specific turret is mechanically structured.
    """

    # oriented with the chassis, unless you don't want it to be, in which case that is your problem
    chassis_odometry_reference_to_turret_base_transform: Transform[
        ChassisOdometryReferencePointFrame, ChassisOrientedTurretBaseFrame
    ]
    yaw_reference_to_pitch_reference_translation: Position[TurretYawReferencePointFrame]
    turret_reference_to_camera_transform: Transform[TurretReferencePointFrame, ColorCameraFrame]
    turret_reference_to_camera_correction_transform: Transform[ColorCameraFrame, ColorCameraFrame]
    turret_reference_to_launcher_transform: Transform[TurretReferencePointFrame, LauncherFrame]
    turret_angle_limits: TurretAngleLimitsConfiguration


@dataclass
class CameraConfiguration:
    """
    A list of camera serial numbers and (optionally) individual Realsense configs.

    Used for multi-camera support.
    If this section is not found in the config file, the Realsense SDK automatically chooses
    which single camera to use. (legacy behavior)
    """

    serial: str
    parameters: RealsenseConfig = RealsenseConfig()
