import cv2  # type: ignore
import numpy as np
import numpy.typing as npt
import torch

from project_otto import robomaster
from project_otto.configuration import ApplicationConfiguration
from project_otto.configuration.deserialization import load_yaml_from_file
from project_otto.frames import WorldFrame
from project_otto.framesets import RealsenseFrameset
from project_otto.framesources import RealsenseConfig, RealsenseFramesetSource
from project_otto.robot_tracking import RobotTracker, TargetGrouper, VariableKMeans
from project_otto.spatial import Position
from project_otto.target_detector import (
    CameraRelativeDetectedTargetSet,
    DetectedTargetPosition,
    LightningTargetDetector,
)


def main():
    config = load_yaml_from_file("example_config.yaml", ApplicationConfiguration)
    detector = LightningTargetDetector.from_weights_checkpoint(config.detector)
    rfs = RealsenseFramesetSource(RealsenseConfig())
    tracker = RobotTracker(
        TargetGrouper(min_radius=0.0, max_radius=0.5, enemy_color=robomaster.TeamColor.BLUE),
        VariableKMeans(age_limit=10, max_window_length=15, max_radius=0.5),
    )
    _ = torch.set_grad_enabled(False)
    cv2.namedWindow("tracker outputs", cv2.WINDOW_NORMAL)
    cv2.namedWindow("camera", cv2.WINDOW_NORMAL)
    while True:
        frames: RealsenseFrameset = rfs.wait_for_frames()
        targets = detector.detect_targets([frames])
        target_set = CameraRelativeDetectedTargetSet.from_detected_rectangles(
            frameset=frames, target_set=targets[0]
        )
        target_list = [
            DetectedTargetPosition[WorldFrame](
                confidence=1.0, color=p.color, position=Position.from_values(p.position.as_tuple())
            )
            for p in target_set.positions
        ]
        tracker.update(target_list)
        print(tracker.centers)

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

        for detection in target_set.positions:
            x, y, _ = detection.position.as_tuple()
            cv2.circle(image, (y_to_vert_pix(y), x_to_horiz_pix(x)), 2, (0, 0, 255), cv2.FILLED)

        for center in tracker.centers:
            x, y, _ = center.as_tuple()
            cv2.circle(image, (y_to_vert_pix(y), x_to_horiz_pix(x)), 2, (255, 0, 0), cv2.FILLED)

        cv2.imshow("tracker outputs", image)
        cv2.imshow("camera", color_preview)
        cv2.waitKey(1)


if __name__ == "__main__":
    main()
