from time import perf_counter
from typing import cast

import cv2  # type: ignore
import numpy as np
import numpy.typing as npt
import torch

from project_otto import robomaster
from project_otto.application_config import ApplicationConfiguration
from project_otto.beyblade_identification import BeybladeIdentifier, BeybladeIdentifierConfiguration
from project_otto.config_deserialization import load_yaml_from_file
from project_otto.frames import WorldFrame
from project_otto.framesets import RealsenseFrameset
from project_otto.framesources import RealsenseFramesetSource
from project_otto.robomaster import TeamColor
from project_otto.robot_clustering import ObserverState, RobotClusterer, RobotClustererConfiguration
from project_otto.spatial import LinearUncertainty, MeasuredPosition, Position
from project_otto.target_detector import (
    CameraRelativeDetectedTargetSet,
    DetectedTargetPosition,
    LightningTargetDetector,
    TargetProjectionUncertaintyConfig,
    WorldDetectedTargetSet,
)
from project_otto.target_tracker import OpenCVKalmanTrackedTarget, TargetTracker
from project_otto.time import Duration
from project_otto.timestamps import JetsonTimestamp, OdometryTimestamp


def main():
    _ = torch.set_grad_enabled(False)

    enemy_color = TeamColor.BLUE

    config = load_yaml_from_file("example_config.yaml", ApplicationConfiguration)
    detector = LightningTargetDetector.from_weights_checkpoint(config.detector)
    rfs = RealsenseFramesetSource(None)

    clustering = RobotClusterer[OpenCVKalmanTrackedTarget].from_config(
        RobotClustererConfiguration(
            radius_prior=0.3,
            min_radius=0.0,
            max_radius=0.5,
            age_limit=Duration(150_000),
            interpolation_coefficient=0.98,
            drag_radius_scale=0.75,
        )
    )

    robot_tracker = TargetTracker(
        config.tracker, config.target_estimation, OpenCVKalmanTrackedTarget
    )

    plate_tracker = TargetTracker(
        config.tracker, config.target_estimation, OpenCVKalmanTrackedTarget
    )

    identifier = BeybladeIdentifier[OpenCVKalmanTrackedTarget](
        BeybladeIdentifierConfiguration(
            max_radius=0.5,
            pulse_indicator_target_radius=0.1,
            pulse_interpolation_coefficient=0.85,
            pulse_interval_prior=Duration.from_seconds(0.4),
            pulse_duration_prior=Duration.from_seconds(0.1),
            relative_velocity_magnitude_threshold=0.7,
            enter_interpolation_coefficient=0.75,
            exit_interpolation_coefficient=0.95,
            indicator_threshold=0.5,
            indicator_z_rejection_threshold=0.6,
        )
    )

    start = perf_counter()
    cv2.namedWindow("tracker outputs", cv2.WINDOW_NORMAL)
    cv2.namedWindow("camera", cv2.WINDOW_NORMAL)
    while True:
        frames: RealsenseFrameset = rfs.wait_for_frames()
        targets = detector.detect_targets([frames])

        target_set = CameraRelativeDetectedTargetSet.from_detected_rectangles(
            frameset=frames,
            target_set=targets[0],
            uncertainty_config=TargetProjectionUncertaintyConfig(
                0.0015,
                0.003,
            ),
        )

        plate_positions = [
            DetectedTargetPosition[WorldFrame](
                confidence=1.0,
                color=p.color,
                measurement=cast(MeasuredPosition[WorldFrame], p.measurement),
            )
            for p in target_set.positions
            if p.color == enemy_color
        ]

        plate_tracker.update(
            WorldDetectedTargetSet(set(plate_positions), target_set.timestamp, OdometryTimestamp(0))
        )

        observer = ObserverState(Position[WorldFrame].of_origin())
        clustering.update(
            observer, plate_tracker.all_tracked_targets, JetsonTimestamp.get_current_time()
        )

        robot_positions = [
            DetectedTargetPosition[WorldFrame](
                confidence=1.0,
                color=enemy_color,
                measurement=MeasuredPosition(
                    p, LinearUncertainty[WorldFrame].from_variances(0.01, 0.01, 0.01)
                ),
            )
            for p in clustering.centers
        ]

        robot_tracker.update(
            WorldDetectedTargetSet(set(robot_positions), target_set.timestamp, OdometryTimestamp(0))
        )

        identifier.update(robot_tracker.all_tracked_targets, plate_tracker.all_tracked_targets)

        color_preview = frames.color  # type: ignore
        for plate in targets[0].plates:
            if plate.color == robomaster.TeamColor.RED:
                cv2.rectangle(
                    color_preview,
                    (plate.rectangle.x0, plate.rectangle.y0),
                    (plate.rectangle.x1, plate.rectangle.y1),
                    (0, 0, 255),
                    5,
                )
            elif plate.color == robomaster.TeamColor.BLUE:
                cv2.rectangle(
                    color_preview,
                    (plate.rectangle.x0, plate.rectangle.y0),
                    (plate.rectangle.x1, plate.rectangle.y1),
                    (255, 0, 0),
                    5,
                )

        image: npt.NDArray[np.uint8] = np.zeros((500, 500, 3), dtype=np.uint8)
        scale = 5

        def x_to_horiz_pix(x: float):
            return max(min(int(x / (scale * 2) * image.shape[1]), image.shape[1]), 0)

        def y_to_vert_pix(x: float):
            x += scale / 2
            return max(min(int(x / scale * image.shape[0]), image.shape[0]), 0)

        for plate in plate_tracker.all_tracked_targets:
            x, y, _ = plate.latest_estimated_position.as_tuple()
            x_v, y_v, _ = plate.latest_estimated_velocity.as_tuple()

            cv2.circle(image, (y_to_vert_pix(y), x_to_horiz_pix(x)), 2, (0, 0, 255), cv2.FILLED)
            image: npt.NDArray[np.uint8] = cv2.arrowedLine(
                image,
                (y_to_vert_pix(y), x_to_horiz_pix(x)),
                (y_to_vert_pix(y + y_v), x_to_horiz_pix(x + x_v)),
                (0, 0, 255),
                2,
            )

        for robot in robot_tracker.all_tracked_targets:
            x, y, _ = robot.latest_estimated_position.as_tuple()
            indicator_color = (0, 255, 0) if identifier.is_robot_beyblading(robot) else (255, 0, 0)
            cv2.circle(image, (y_to_vert_pix(y), x_to_horiz_pix(x)), 2, indicator_color, cv2.FILLED)

        now = perf_counter()
        print(f"{(now - start)*1000:.2f}")
        start = now
        cv2.imshow("tracker outputs", image)
        cv2.imshow("camera", color_preview)
        cv2.waitKey(1)


if __name__ == "__main__":
    main()
