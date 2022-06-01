import logging
from typing import Callable, Dict, Optional, TypeVar

from project_otto._camera_config import RealsenseConfig
from project_otto.application_config import ApplicationConfiguration, VideoDumperConfiguration
from project_otto.beyblade_identification import BeybladeIdentifier
from project_otto.data_logging import LogDirectorySelector, VideoDumper
from project_otto.frames import ColorCameraFrame
from project_otto.image import Frameset, FrameSource
from project_otto.odometry import TurretOdometryState
from project_otto.target_selection import TargetSelector
from project_otto.target_tracker import OpenCVKalmanTrackedTarget, TargetTracker
from project_otto.time import TimestampedHistoryBuffer
from project_otto.timestamps import JetsonTimestamp
from project_otto.turret._turret import Turret, TurretId

FrameSourceType = TypeVar(
    "FrameSourceType", bound="FrameSource[ColorCameraFrame, JetsonTimestamp]", covariant=True
)


def init_cameras(
    config: ApplicationConfiguration,
    create_camera_from_serial_number: Callable[[Optional[str], RealsenseConfig], FrameSourceType],
) -> Dict[int, FrameSourceType]:
    """
    Initializes a series of :class:`Framesource`'s based on a configuration.

    Constructs a :class:`Framesource` for each camera in the configuration and maps them to id
    numbers.

    If the config doesn't specify that multiple cameras exist, this will default to opening one.

    Args:
        config: The config with how many cameras to create. This is stored in config.cameras.
        create_camera_from_serial_number: A constructor noting which type of :class:`Framesource`
        to create. An example would be
        ":class:`RealsenseFramesetSource`"
    Returns:
        A dictionary mapping each initialized :class:`Framesource` with the corresponding config id
        number.
    Throws:
        A ValueError if the provided configuration has a camera configuration that exists but is
        empty. If no camera configuration is intended, don't include it.
    """
    id_to_camera_mapping: Dict[int, FrameSourceType] = {}
    if config.cameras is not None and len(config.cameras) == 0:
        raise ValueError("Configuration camera dictionary exists but is empty.")
    if config.cameras:
        for id, camera in config.cameras.items():
            frameset_source = create_camera_from_serial_number(
                camera.serial, config.camera_intrinsics_config
            )
            id_to_camera_mapping[id] = frameset_source
    else:
        logging.info("No camera config found, starting default camera")
        frameset_source = create_camera_from_serial_number(None, config.camera_intrinsics_config)
        id_to_camera_mapping[0] = frameset_source
    return id_to_camera_mapping


def init_turrets(
    config: ApplicationConfiguration,
    cameras: Dict[int, FrameSourceType],
    log_dir: Optional[str],
    log_selector: LogDirectorySelector,
    video_dumper_cls: Callable[
        [str, VideoDumperConfiguration], VideoDumper[Frameset[ColorCameraFrame, JetsonTimestamp]]
    ],
) -> Dict[TurretId, Turret]:
    """
    Constructs a series of :class:`Turret`s, one for each camera.

    For each passed in :class:`Framesource`, construct a :class:`Turret` object, complete with
    personal odometry buffer, video dumper, target tracker, and :class:`Framesource` with the same
    id.

    Note that the video dumper is only created if a log_dir is passed in.

    Args:
        config: The application config. Stores relevant details on how certain fields are created.
        cameras: A mapping from id to camera.
        log_dir: An optional directory to store video dumper footage in.
        log_selector: A class that chooses how to initialize the directory for logging information.
    Returns:
        A dictionary of turret ids to initialized turrets.
    Throws:
        :class:`ValueError` if the camera ids and the configured turret ids aren't a one-to-one
        match.
    """
    # Assert that each turret matches with each camera
    if config.cameras and config.turret_info.keys() != config.cameras.keys():
        raise ValueError("Config turret and camera ids don't match.")

    turret_dict: Dict[TurretId, Turret] = {}
    for id, framesource in sorted(cameras.items(), key=lambda item: item[0]):
        odom_buffer = TimestampedHistoryBuffer[JetsonTimestamp, TurretOdometryState].from_config(
            config.odometry_buffer
        )

        target_tracker = TargetTracker(
            config.tracker, config.target_estimation, OpenCVKalmanTrackedTarget
        )

        robot_tracker = TargetTracker(
            config.tracker, config.target_estimation, OpenCVKalmanTrackedTarget
        )

        target_selector = TargetSelector[OpenCVKalmanTrackedTarget](
            BeybladeIdentifier[OpenCVKalmanTrackedTarget](config.beyblade_identifier),
            max_radius=config.target_selector.max_radius,
        )

        # Initialize the log directory and video dumper directory
        # Only initialize the camera folder if there are multiple cameras
        if log_dir and len(cameras) != 1:
            camera_dir = log_selector.create_camera_dir(log_dir, id)
        else:
            camera_dir = None
            logging.error("Failed to create logging dir, video dumper will not be enabled")
        if log_dir and camera_dir:
            video_dumper = video_dumper_cls(camera_dir, config.video_dumper)
        else:
            video_dumper = None
            logging.error("Failed to create camera logging dir, video dumper will not be enabled")

        turret_id = TurretId(id)
        turret_dict[turret_id] = Turret(
            config,
            turret_id,
            framesource,
            odom_buffer,
            config.turret_info[id],
            video_dumper,
            target_tracker,
            robot_tracker,
            target_selector,
        )
    return turret_dict
