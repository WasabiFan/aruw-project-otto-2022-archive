"""
Kalman filter RMSE evaluation script assuming a stationary camera.
"""

import math

import torch

from project_otto.application_config import ApplicationConfiguration
from project_otto.config_deserialization import load_yaml_from_file
from project_otto.frames import (
    ChassisOdometryReferencePointFrame,
    ChassisOrientedTurretBaseFrame,
    ColorCameraFrame,
    LauncherFrame,
    TurretBaseReferencePointFrame,
    TurretPitchReferencePointFrame,
    TurretReferencePointFrame,
    TurretYawReferencePointFrame,
    WorldFrame,
)
from project_otto.framesources import RealsenseFramesetSource
from project_otto.spatial import MeasuredPosition, Position, Transform
from project_otto.target_detector import (
    CameraRelativeDetectedTargetSet,
    LightningTargetDetector,
    TargetProjectionUncertaintyConfig,
    WorldDetectedTargetSet,
)
from project_otto.target_tracker import (
    OpenCVKalmanTrackedTarget,
    TargetConfiguration,
    TargetTracker,
)
from project_otto.timestamps import JetsonTimestamp, OdometryTimestamp
from project_otto.transform_providers import TurretTransformProvider


class EvalKalmanTrackedTarget(OpenCVKalmanTrackedTarget):
    """
    KalmanTrackedTarget with RMSE calculation.
    """

    def __init__(
        self,
        config: TargetConfiguration,
        init_measurement: MeasuredPosition[WorldFrame],
        init_timestamp: JetsonTimestamp,
        instance_id: int,
    ):
        self._sum = 0
        self._num = 0

        super().__init__(config, init_measurement, init_timestamp, instance_id)

    def update_from_new_position_measurement(
        self, measurement: MeasuredPosition[WorldFrame], timestamp: JetsonTimestamp
    ):
        """
        Update step with extra step accumulating residual.
        """
        prediction = self.extrapolate_position(timestamp)
        self._sum += (Position.distance(measurement.position, prediction)) ** 2
        self._num += 1

        super().update_from_new_position_measurement(measurement, timestamp)

    @property
    def rmse(self) -> float:
        """Returns root mean square error."""
        return math.sqrt(self._sum / self._num)


def main():

    config = load_yaml_from_file("example_config.yaml", ApplicationConfiguration)
    rfs = RealsenseFramesetSource(None)
    detector = LightningTargetDetector.from_weights_checkpoint(config.detector)
    tracker = TargetTracker(config.tracker, config.target_estimation, EvalKalmanTrackedTarget)

    world_frame_to_chassis_odometry_reference_point_frame_transform = Transform[
        WorldFrame, ChassisOdometryReferencePointFrame
    ].of_identity()
    chassis_odometry_reference_point_frame_to_turret_base_frame_transform = Transform[
        ChassisOdometryReferencePointFrame, ChassisOrientedTurretBaseFrame
    ].of_identity()
    turret_base_frame_to_yaw_reference_point_frame_transform = Transform[
        TurretBaseReferencePointFrame, TurretYawReferencePointFrame
    ].of_identity()
    yaw_reference_frame_to_pitch_reference_frame_transform = Transform[
        TurretYawReferencePointFrame, TurretPitchReferencePointFrame
    ].of_identity()
    turret_reference_point_frame_to_launcher_frame_transform = Transform[
        TurretReferencePointFrame, LauncherFrame
    ].of_identity()
    turret_reference_point_frame_to_color_camera_frame_transform = Transform[
        TurretReferencePointFrame, ColorCameraFrame
    ].of_identity()

    transform_provider = TurretTransformProvider(
        world_frame_to_chassis_odometry_reference_point_frame_transform,
        chassis_odometry_reference_point_frame_to_turret_base_frame_transform,
        turret_base_frame_to_yaw_reference_point_frame_transform,
        yaw_reference_frame_to_pitch_reference_frame_transform,
        turret_reference_point_frame_to_launcher_frame_transform,
        turret_reference_point_frame_to_color_camera_frame_transform,
    )

    with torch.set_grad_enabled(False):

        rmse_sum = 0
        rmse_sum_counter = 0
        total_rmse_sum = 0
        total_sum_counter = 0

        print("Entering loop...")

        while True:
            # Receive frames
            frameset = rfs.wait_for_frames()

            # Detect plates
            (detected_plates,) = detector.detect_targets([frameset])

            # Transform
            camera_relative_detected_targets = (
                CameraRelativeDetectedTargetSet.from_detected_rectangles(
                    frameset, detected_plates, TargetProjectionUncertaintyConfig(0.001, 0.003)
                )
            )
            world_relative_detected_targets = WorldDetectedTargetSet.from_camera_relative(
                camera_relative_detected_targets,
                transform_provider,
                OdometryTimestamp(0),
            )

            # Correlate and update tracker
            tracker.update(world_relative_detected_targets)

            for target in tracker.all_tracked_targets:
                rmse_sum += target.rmse
                rmse_sum_counter += 1

            if rmse_sum_counter > 100:
                print(f"KF RMSE: {rmse_sum / rmse_sum_counter}")
                total_rmse_sum += rmse_sum
                total_sum_counter += rmse_sum_counter
                print(f"Aggregate RMSE: {total_rmse_sum / total_sum_counter}")
                rmse_sum = 0
                rmse_sum_counter = 0


if __name__ == "__main__":
    main()
