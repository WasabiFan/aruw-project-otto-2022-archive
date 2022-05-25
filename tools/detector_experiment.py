"""
Runs the detector on frames from the Realsense.
"""

import time

import cv2  # type: ignore
import torch

from project_otto.application_config import ApplicationConfiguration
from project_otto.config_deserialization import load_yaml_from_file
from project_otto.framesources import RealsenseConfig, RealsenseFramesetSource
from project_otto.robomaster import TeamColor
from project_otto.target_detector import LightningTargetDetector


def main():
    """
    This is a good docstring.
    """
    rs_conf = RealsenseConfig()
    app_conf = load_yaml_from_file("example_config.yaml", ApplicationConfiguration)

    source = RealsenseFramesetSource(None, rs_conf)
    detector = LightningTargetDetector.from_weights_checkpoint(app_conf.detector)

    fourcc = cv2.VideoWriter_fourcc(*"XVID")  # type: ignore
    video_writer = cv2.VideoWriter(  # type: ignore
        "output.avi", fourcc, rs_conf.color_fps, (rs_conf.color_width, rs_conf.color_height)
    )

    with torch.no_grad():
        for _ in range(1000):
            frameset = source.wait_for_frames()
            # print(frameset.time)
            start = time.time()
            target_set = detector.detect_targets([frameset])
            end = time.time()
            delta = end - start
            print(len(target_set[0].plates))
            print(f"latency: {delta * 1000}, \tfps: \t {1/delta}")

            img = frameset.color  # type: ignore
            for plate in target_set[0].plates:
                if plate.color == TeamColor.RED:
                    cv2.rectangle(
                        img,
                        (plate.rectangle.x0, plate.rectangle.y0),
                        (plate.rectangle.x1, plate.rectangle.y1),
                        (0, 0, 255),
                        5,
                    )
                elif plate.color == TeamColor.BLUE:
                    cv2.rectangle(
                        img,
                        (plate.rectangle.x0, plate.rectangle.y0),
                        (plate.rectangle.x1, plate.rectangle.y1),
                        (255, 0, 0),
                        5,
                    )

                print(plate)

            video_writer.write(img)

        print()
        video_writer.release()


if __name__ == "__main__":
    main()
