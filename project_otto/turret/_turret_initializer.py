import logging
import os
from typing import Callable, Dict, Optional, TypeVar

from project_otto._camera_config import RealsenseConfig
from project_otto.application_config import ApplicationConfiguration, VideoDumperConfiguration
from project_otto.beyblade_identification import BeybladeIdentifier
from project_otto.data_logging import VideoDumper
from project_otto.frames import ColorCameraFrame
from project_otto.image import Frameset, FrameSource
from project_otto.odometry import TurretOdometryState
from project_otto.robot_clustering import RobotClusterer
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


def _create_camera_save_dir(current_session_path: Optional[str], camera_id: int) -> Optional[str]:
    """
    Creates and returns path to the new subdirectory for video recordings for the camera_id.

    Creates a new subdirectory named `camera_{camera_id}`,
    where {camera_id} is the given camera id.

    Returns:
        Path to camera video directory
    """
    if current_session_path is None:
        return None

    save_path = os.path.join(current_session_path, f"camera_{camera_id}")
    try:
        os.makedirs(save_path)
        logging.info(f'New camera video directory "{save_path}" created')
    except OSError as e:
        logging.error("Failed to create camera video directory", exc_info=e)
        return None

    return save_path


def _create_video_dumper(
    turret_id: TurretId,
    all_cameras: Dict[int, FrameSourceType],
    log_dir: Optional[str],
    config: VideoDumperConfiguration,
    video_dumper_cls: Callable[
        [str, VideoDumperConfiguration], VideoDumper[Frameset[ColorCameraFrame, JetsonTimestamp]]
    ],
) -> Optional[VideoDumper[Frameset[ColorCameraFrame, JetsonTimestamp]]]:
    # Only initialize the camera subfolder if there are multiple cameras
    camera_dir: Optional[str]
    if len(all_cameras) == 1:
        camera_dir = log_dir
    else:
        camera_dir = _create_camera_save_dir(log_dir, turret_id.id)

    if not camera_dir:
        logging.error(
            f"Failed to create camera dir for turret {turret_id}, video dumper will not be enabled"
        )
        return None

    return video_dumper_cls(camera_dir, config)


def init_turrets(
    config: ApplicationConfiguration,
    cameras: Dict[int, FrameSourceType],
    log_dir: Optional[str],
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
    for turret_id_number, framesource in sorted(cameras.items(), key=lambda item: item[0]):
        odom_buffer = TimestampedHistoryBuffer[JetsonTimestamp, TurretOdometryState].from_config(
            config.odometry_buffer
        )

        target_tracker = TargetTracker(
            config.tracker, config.target_estimation, OpenCVKalmanTrackedTarget
        )

        robot_clusterer = RobotClusterer[OpenCVKalmanTrackedTarget].from_config(
            config.robot_clusterer
        )

        robot_tracker = TargetTracker(
            config.tracker, config.target_estimation, OpenCVKalmanTrackedTarget
        )

        target_selector = TargetSelector[OpenCVKalmanTrackedTarget](
            BeybladeIdentifier[OpenCVKalmanTrackedTarget](config.beyblade_identifier),
            max_radius=config.target_selector.max_radius,
        )

        turret_id = TurretId(turret_id_number)
        video_dumper = _create_video_dumper(
            turret_id, cameras, log_dir, config.video_dumper, video_dumper_cls
        )

        turret_dict[turret_id] = Turret(
            config,
            turret_id,
            framesource,
            odom_buffer,
            config.turret_info[turret_id_number],
            video_dumper,
            target_tracker,
            robot_clusterer,
            robot_tracker,
            target_selector,
        )
    return turret_dict
