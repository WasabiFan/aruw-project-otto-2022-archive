"""
Main Loop that runs the vision process.
"""

import argparse
import http.server
import logging
import os
from threading import Thread
from time import perf_counter
from types import TracebackType
from typing import Any, Dict, List, Optional, Sequence, Set, Type

import numpy as np
import numpy.typing as npt
import torch

from project_otto.application_config import ApplicationConfiguration
from project_otto.config_deserialization import load_merged_yaml_from_files
from project_otto.data_logging import (
    HWAccelVideoDumper,
    LogDirectorySelector,
    configure_global_logger,
)
from project_otto.frames import ColorCameraFrame, WorldFrame
from project_otto.framesources import (
    RealsenseConfig,
    RealsenseFramesetSource,
    hardware_reset,
    reset_usb_connection,
)
from project_otto.graphics import DebugRenderer
from project_otto.handlers import (
    OdometryMessageHandler,
    RebootMessageHandler,
    RefereeRobotIDMessageHandler,
    SelectNewTargetMessageHandler,
    ShutdownMessageHandler,
)
from project_otto.host_communications import RobotIdentityManager, SelectNewTargetRequestManager
from project_otto.image import Frameset
from project_otto.messages import AutoAimTargetUpdateMessage, TargetUpdateTurretState
from project_otto.odometry import ChassisOdometryState
from project_otto.robomaster import TeamColor
from project_otto.robot_clustering import ObserverState, RobotClusterer
from project_otto.spatial import LinearUncertainty, MeasuredPosition, Position, Vector
from project_otto.target_detector import DetectedTargetPosition, LightningTargetDetector
from project_otto.target_selection import FireRate
from project_otto.target_tracker import OpenCVKalmanTrackedTarget
from project_otto.time import TimestampedHistoryBuffer
from project_otto.timestamps import JetsonTimestamp
from project_otto.turret import Turret, TurretId, TurretUpdateResult, init_cameras, init_turrets
from project_otto.uart import CppSerialSerial, PerseveringReceiver, RxHandler, Transceiver
from project_otto.update_rate_monitor import UpdateRateMonitor
from project_otto.webserver import StreamingHandler


class CommandlineOptions:
    """
    Commandline options for the main application.
    """

    config_paths: List[str]
    is_silent: bool
    verbosity: int

    def __init__(self, argparse_namespace: argparse.Namespace):
        self.config_paths = argparse_namespace.config_paths
        self.is_silent = argparse_namespace.silent
        self.verbosity = logging.getLevelName(argparse_namespace.verbose)


def _positions_to_robot_targets(
    detection_confidence: float,
    team_color: TeamColor,
    uncertainty: LinearUncertainty[WorldFrame],
    positions: Sequence[Position[WorldFrame]],
) -> Set[DetectedTargetPosition[WorldFrame]]:
    return set(
        DetectedTargetPosition(detection_confidence, team_color, MeasuredPosition(x, uncertainty))
        for x in positions
    )


class MainApplication:
    """
    The top-level Project Otto application.
    """

    def __init__(self, config: ApplicationConfiguration, cli_config: CommandlineOptions):
        self._config = config

        self._chassis_buffer: TimestampedHistoryBuffer[
            JetsonTimestamp, ChassisOdometryState
        ] = TimestampedHistoryBuffer.from_config(self._config.odometry_buffer)
        self._turrets: Dict[TurretId, Turret] = {}
        self._cli_config = cli_config
        # TODO: add to config file once defaults are supported
        # https://gitlab.com/aruw/vision/project-otto/-/issues/162
        self._realsense_config = RealsenseConfig()

        self._target_selection_request_manager = SelectNewTargetRequestManager()
        self._robot_identity_manager = RobotIdentityManager()
        self._selected_target: Optional[OpenCVKalmanTrackedTarget] = None

        self._update_rate_monitor = UpdateRateMonitor()
        self._is_initialized = False

    def initialize(self):
        """
        Performs one-time initialization of the system.

        This includes preparing all internal state and opening connections to remote devices like
        the RealSense or serial port. Starts background threads as needed.
        """
        if self._is_initialized:
            raise RuntimeError("Application already initialized but initialize() called again")

        log_selector = LogDirectorySelector(self._config.logging)
        log_selector.create_root_save_dir()

        # Give the logger a temporary configuration which logs to a shared file. The "real" config
        # will give it a proper per-session target file. However, we want _something_ in case it
        # errors.
        fallback_txt_log_path = os.path.join(self._config.logging.root_dir, "early_load_log.txt")
        configure_global_logger(
            fallback_txt_log_path,
            JetsonTimestamp.get_current_time,
            self._cli_config.is_silent,
            self._cli_config.verbosity,
        )

        logging.info("Beginning pre-initialization for new session ====================")

        self._log_dir = log_selector.create_log_dir()

        if self._log_dir is not None:
            txt_log_path = os.path.join(self._log_dir, "log.txt")
            logging.info(f"Transitioning to new log file {txt_log_path}")
            configure_global_logger(
                txt_log_path,
                JetsonTimestamp.get_current_time,
                self._cli_config.is_silent,
                self._cli_config.verbosity,
            )
        else:
            logging.error("Failed to initialize log directory, continuing with shared log file...")

        start_time = perf_counter()
        logging.info("Beginning initialization")

        _ = torch.set_grad_enabled(False)

        if self._config.realsense_reset.reset_usb:
            reset_usb_connection(
                self._config.realsense_reset.vendor_id, self._config.realsense_reset.product_id
            )
        import time

        time.sleep(1)
        if self._config.realsense_reset.reset_hardware:
            hardware_reset()
        time.sleep(8)
        logging.info("Initializing RealSense...")
        RealsenseFramesetSource.log_camera_info()
        self._cameras = init_cameras(self._config, RealsenseFramesetSource.__call__)
        self._turrets = init_turrets(
            self._config, self._cameras, self._log_dir, log_selector, HWAccelVideoDumper.__call__
        )

        logging.info("Opening MCB UART port...")
        self._mcb_comms_serial = CppSerialSerial.from_config(self._config.mcb_comms)
        self._mcb_comms = Transceiver(
            self._config.mcb_comms,
            self._build_message_handlers(),
            self._mcb_comms_serial,
            JetsonTimestamp.get_current_time,
        )
        self.mcb_comms_persevering_receiver = PerseveringReceiver(
            self._mcb_comms, self._config.persevering_receiver.max_num_parse_errors
        )

        logging.info("Loading detector model...")
        self._detector = LightningTargetDetector.from_weights_checkpoint(self._config.detector)

        logging.info("Starting comms thread...")
        self._uart_thread = Thread(
            name="mcb_uart_thread",
            target=self.mcb_comms_persevering_receiver.process_in,
            daemon=True,
        )
        self._uart_thread.start()

        logging.info(f"Starting webserver on localhost:{self._config.server.port}...")
        self._streaming_handler = StreamingHandler(
            self._config.server.stream_fps, self._config.server.jpeg_quality
        )
        self._webserver = http.server.HTTPServer(
            ("0.0.0.0", self._config.server.port),
            self._streaming_handler,  # type: ignore
        )
        self._webserver.timeout = self._config.server.timeout.duration_seconds
        self._webserver_thread = Thread(
            name="webserver_thread", target=self._webserver.serve_forever, daemon=True
        )
        self._webserver_thread.start()

        logging.info("Initializing Trackers...")

        self._robot_clusterer = RobotClusterer[OpenCVKalmanTrackedTarget].from_config(
            self._config.robot_clusterer
        )

        end_time = time.perf_counter()
        logging.info(f"Initialization complete after {end_time-start_time:.2f}s")

        self._is_initialized = True

    def terminate(self):
        """
        Releases resources that the application is using and prepares for exit.
        """
        for turret_id in self._turrets.keys():
            video_dumper = self._turrets[turret_id].video_dumper
            if video_dumper:
                video_dumper.stop()
        self._mcb_comms_serial.close()
        self._webserver.shutdown()
        self._webserver.server_close()

    def __enter__(self):
        """
        Context manager entry. Initializes app if not already initialized.
        """
        if not self._is_initialized:
            self.initialize()
        return self

    def __exit__(
        self,
        exc_type: Optional[Type[BaseException]],
        exc_val: Optional[BaseException],
        exc_tb: Optional[TracebackType],
    ):
        """
        Context manager exit. Terminates application.
        """
        self.terminate()

    def _build_message_handlers(self) -> Sequence[RxHandler[Any, JetsonTimestamp]]:
        return [
            OdometryMessageHandler(self._chassis_buffer, self._turrets),
            RebootMessageHandler(),
            ShutdownMessageHandler(),
            SelectNewTargetMessageHandler(self._target_selection_request_manager),
            RefereeRobotIDMessageHandler(self._robot_identity_manager),
        ]

    # TODO: Boilerplate with target tracker
    def _merge_tracked_targets(
        self,
        tracked_target_list_1: List[OpenCVKalmanTrackedTarget],
        tracked_target_list_2: List[OpenCVKalmanTrackedTarget],
        max_radius: float,
    ):
        merged_list = tracked_target_list_1.copy()
        for tracked_target_2 in tracked_target_list_2:
            closest_target = min(
                merged_list,
                key=lambda target: Position.distance(
                    tracked_target_2.latest_estimated_position, target.latest_estimated_position
                ),
                default=None,
            )
            if (
                closest_target is not None
                and Position.distance(
                    closest_target.latest_estimated_position,
                    tracked_target_2.latest_estimated_position,
                )
                <= max_radius
            ):
                merged_list[merged_list.index(closest_target)] = OpenCVKalmanTrackedTarget(
                    self._config.target_estimation,
                    MeasuredPosition.mean(
                        MeasuredPosition(
                            closest_target.latest_estimated_position,
                            closest_target.latest_uncertainty,
                        ),
                        MeasuredPosition(
                            tracked_target_2.latest_estimated_position,
                            tracked_target_2.latest_uncertainty,
                        ),
                    ),
                    closest_target.latest_update_timestamp,
                    0,
                )
            else:
                merged_list.append(tracked_target_2)

        return merged_list

    def _send_auto_aim_update_to_host(
        self,
        turretid_to_timestamp: Dict[TurretId, JetsonTimestamp],
    ):
        # TODO: distasteful
        odometry_timestamp = self._turrets[
            TurretId(0)
        ].target_tracker.world_state_odometry_timestamp
        assert odometry_timestamp is not None

        def _compute_target(turret: Turret) -> TargetUpdateTurretState:
            jetson_timestamp = turretid_to_timestamp[turret.turret_id]
            if turret.target_selector.target_with_score is not None:
                fire_rate = turret.target_selector.target_with_score.fire_rate(
                    turret.config.target_selector.fire_rate_score_threshold
                )

                score = turret.target_selector.target_with_score.score

                print(f"sending {turret.turret_id} fire rate {fire_rate} derived from {score}")
            if turret.target_selector.target_with_score is None:
                aim_message = TargetUpdateTurretState.without_target(odometry_timestamp)
            elif estimator := turret.target_selector.target_pulse_estimator:
                jetson_target_time = estimator.round_up(jetson_timestamp)
                offset_duration = jetson_target_time - jetson_timestamp

                aim_message = TargetUpdateTurretState.with_timed_shots(
                    turret.target_selector.target_with_score.target.latest_estimated_position,
                    turret.target_selector.target_with_score.target.latest_estimated_velocity,
                    Vector[WorldFrame](0, 0, 0),
                    odometry_timestamp,
                    offset_duration,
                    estimator.interval,
                    estimator.duration,
                    FireRate.HIGH,
                )
            else:
                fire_rate = turret.target_selector.target_with_score.fire_rate(
                    self._config.target_selector.fire_rate_score_threshold
                )
                aim_message = TargetUpdateTurretState.with_target(
                    turret.target_selector.target_with_score.target.latest_estimated_position,
                    turret.target_selector.target_with_score.target.latest_estimated_velocity,
                    Vector[WorldFrame](0, 0, 0),
                    odometry_timestamp,
                    fire_rate,
                )
            return aim_message

        ordered_turret_ids = sorted(self._turrets.keys(), key=lambda key: key.id)
        turret_targets = list(
            map(_compute_target, [self._turrets[key] for key in ordered_turret_ids])
        )
        self._mcb_comms.send(AutoAimTargetUpdateMessage(turret_targets))

    def _update_fps_logging(self):
        time_since_fps_log = self._update_rate_monitor.duration_since_reset
        if time_since_fps_log > self._config.core.fps_log_interval:
            average_update_period = self._update_rate_monitor.average_update_period
            if average_update_period is None:
                average_fps = 0
            else:
                average_fps = average_update_period.frequency_hz
            self._update_rate_monitor.reset()

            logging.info(
                f"Average FPS over last {time_since_fps_log.duration_seconds:.2f} seconds: "
                + f"{average_fps:.2f}"
            )
            if average_fps < self._config.core.fps_log_low_fps_threshold:
                logging.warning(f"Average FPS below {self._config.core.fps_log_low_fps_threshold}")

    def run_forever(self):
        """
        Runs Project Otto forever.
        """
        logging.info("Entering main loop...")

        self._update_rate_monitor.reset()

        while True:
            # Check UART status
            if not self._uart_thread.is_alive():
                logging.critical("UART Thread died, terminating...")
                break

            robot_identity = self._robot_identity_manager.identity
            if robot_identity is None:
                logging.warning("No known robot ID, skipping frame processing")
                continue

            did_find_odometry = True
            turretid_to_frameset: Dict[TurretId, Frameset[ColorCameraFrame, JetsonTimestamp]] = {}

            # Receive frames for each turret
            for turret_id, turret in self._turrets.items():
                # Receive frames
                frameset = turret.frameset_source.wait_for_frames()
                turretid_to_frameset[turret_id] = frameset
                # Save new frame to recording
                if turret.video_dumper:
                    turret.video_dumper.add_frame(frameset)
                    turret.video_dumper.check_for_messages()
                    turret.video_dumper.stop_if_out_of_disk_space()

            # Detect plates for all turrets together
            turret_ids = list(turretid_to_frameset.keys())
            turret_ids.sort(key=lambda id: id.id)
            detected_plates = self._detector.detect_targets(
                [turretid_to_frameset[id] for id in turret_ids]
            )

            # Update each turret's state
            turretid_to_turret_update_result: Dict[TurretId, TurretUpdateResult] = {}
            for turret_id in turret_ids:
                frameset = turretid_to_frameset[turret_id]
                detections = detected_plates[turret_id.id]
                state = self._turrets[turret_id].update(
                    robot_identity,
                    frameset,
                    detections,
                    self._chassis_buffer,
                )
                if not state:
                    did_find_odometry = False
                    break
                turretid_to_turret_update_result[turret_id] = state

            if not did_find_odometry:
                continue

            chronological_turret_ids = sorted(
                turret_ids, key=lambda turret_id: turretid_to_frameset[turret_id].time
            )

            merged_target_list = []
            for turret_id in turret_ids:
                merged_target_list = self._merge_tracked_targets(
                    merged_target_list,
                    self._turrets[turret_id].target_tracker.all_tracked_targets,
                    self._config.target_merge_max_distance,
                )

            # Define the timestamp we're going to use to update the shared clusterers
            current_frameset_time: JetsonTimestamp = turretid_to_frameset[
                chronological_turret_ids[-1]
            ].time
            observer_state = ObserverState(
                turretid_to_turret_update_result[TurretId(0)].chassis_odometry.position
            )
            self._robot_clusterer.update(
                observer_state=observer_state,
                targets=merged_target_list,
                current_time=current_frameset_time,
            )

            # Robots don't have confidence or color, but we need a WorldDetectedTargetSet.
            # TODO: Fix the data structures so that we don't need to build a dummy target set.
            for turret_id in turret_ids:
                current_frameset_time: JetsonTimestamp = turretid_to_frameset[turret_id].time
                observer_state = ObserverState(
                    turretid_to_turret_update_result[turret_id].chassis_odometry.position
                )
                clustered_detected_target_positions = _positions_to_robot_targets(
                    detection_confidence=1.0,
                    team_color=TeamColor.BLUE,
                    uncertainty=LinearUncertainty[WorldFrame].from_variances(
                        *[self._config.robot_uncertainty.robot_position_variance] * 3
                    ),
                    positions=self._robot_clusterer.targets(observer_state),
                )

                self._turrets[turret_id].update_robots(
                    clustered_detected_target_positions, current_frameset_time
                )

                # Update selected target
                self._turrets[turret_id].update_selector(
                    turretid_to_turret_update_result[turret_id].transform_provider
                )

            # Force a reselection if asked
            target_select_message = self._target_selection_request_manager.consume_queued_request()
            if target_select_message is not None:
                logging.info(
                    f"Received target reselection message {target_select_message.request_id}"
                )

                for turret_id in turret_ids:
                    original_target = self._turrets[turret_id].target_selector.robot_target
                    self._turrets[turret_id].target_selector.reselect()
                    new_target = self._turrets[turret_id].target_selector.robot_target
                    original_id = original_target.instance_id if original_target else None
                    new_id = new_target.instance_id if new_target else None

                    logging.info(
                        f"Performed target reselection for turret {turret_id.id}: {original_id} -> "
                        + f"{new_id}"
                    )

            if self._streaming_handler.has_client:
                frame_list: List[npt.NDArray[np.uint8]] = []
                for turret_id, frame in turretid_to_frameset.items():
                    turret = self._turrets[turret_id]
                    update_result = turretid_to_turret_update_result[turret_id]
                    transform_provider = update_result.transform_provider
                    transform = (
                        transform_provider.camera_frame_to_world_frame_transform.get_inverse()
                    )
                    chassis_odometry = update_result.chassis_odometry
                    rejected_detected_plates = update_result.rejected_detected_plates
                    filtered_plates = update_result.filtered_plates

                    debug = DebugRenderer(
                        self._config.debug_frame, frame, transform, chassis_odometry.position
                    )

                    debug.render_detected_plates(filtered_plates)
                    debug.render_rejected_detected_plates(
                        rejected_detected_plates.difference(filtered_plates)
                    )
                    debug.render_estimated_target_positions(
                        turret.target_tracker.all_tracked_targets,
                        is_robot=False,
                    )
                    debug.render_estimated_plate_velocities(
                        turret.target_tracker.all_tracked_targets
                    )
                    debug.render_estimate_uncertainties(turret.target_tracker.all_tracked_targets)
                    debug.render_estimated_target_positions(
                        turret.robot_tracker.all_tracked_targets,
                        is_robot=True,
                    )
                    debug.render_identities(
                        turret.robot_tracker.all_tracked_targets,
                        selected_instance_id=(
                            turret.target_selector.robot_target.instance_id
                            if turret.target_selector.robot_target
                            else None
                        ),
                        is_active_aim_target=(
                            turret.target_selector.target is turret.target_selector.robot_target
                        ),
                        is_robot=True,
                    )
                    debug.render_identities(
                        # TODO: Different identities on each view? Disturbing.
                        turret.target_tracker.all_tracked_targets,
                        selected_instance_id=(
                            turret.target_selector.plate_target.instance_id
                            if turret.target_selector.plate_target
                            else None
                        ),
                        is_active_aim_target=(
                            turret.target_selector.target is turret.target_selector.plate_target
                        ),
                        is_robot=False,
                    )
                    debug.render_robot_to_plate_radius(
                        turret.config.target_selector.max_radius,
                        turret.robot_tracker.all_tracked_targets,
                    )
                    debug.render_robot_plate_orbits(self._robot_clusterer.orbits)
                    # draw FPS in corner
                    if self._update_rate_monitor.average_update_period is not None:
                        debug.render_fps(
                            self._update_rate_monitor.average_update_period.frequency_hz
                        )
                    frame_list.append(debug.combo_frame)
                self._streaming_handler.on_receive_frame(np.hstack(frame_list))

            # Send updated target data to MCB
            turretid_to_timestamp = {id: frames.time for id, frames in turretid_to_frameset.items()}
            self._send_auto_aim_update_to_host(turretid_to_timestamp)

            # Update FPS counters and logging
            self._update_rate_monitor.register_update_complete()
            self._update_fps_logging()


def _build_argument_parser() -> argparse.ArgumentParser:
    """
    Initialize commandline argument parser.
    """
    parser = argparse.ArgumentParser(description="Project-Otto Main Program.")
    _ = parser.add_argument(
        "config_paths",
        metavar="config_filenames",
        type=str,
        help="configuration filenames",
        nargs="*",
    )
    _ = parser.add_argument(
        "-s",
        "--silent",
        action="store_true",
        default=False,
        help="silent mode, suppress all log on screen",
    )
    _ = parser.add_argument(
        "-v",
        "--verbose",
        nargs="?",
        choices=["FATAL", "ERROR", "WARNING", "INFO", "DEBUG"],
        type=str,
        const="DEBUG",
        default="INFO",
        help="Set Logging verbosity level. Default is WARNING.",
    )
    return parser


def main():
    """
    Application entry point.
    """
    parser = _build_argument_parser()
    cli_config = CommandlineOptions(parser.parse_args())

    config_paths = cli_config.config_paths
    config = load_merged_yaml_from_files(config_paths, ApplicationConfiguration)
    try:
        with MainApplication(config, cli_config) as app:
            app.run_forever()
    except Exception:
        logging.critical("Unhandled exception in main", exc_info=True)


if __name__ == "__main__":
    main()
