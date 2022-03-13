"""
Runs the detector and computes mean/variance of resulting camera-relative positions.
"""

import numpy as np
import numpy.typing as npt
import torch

from project_otto.configuration import ApplicationConfiguration
from project_otto.configuration.deserialization import load_yaml_from_file
from project_otto.framesources import RealsenseConfig, RealsenseFramesetSource
from project_otto.target_detector import CameraRelativeDetectedTargetSet, LightningTargetDetector


def main():
    """
    Evaluates empirical variance of measurement for an assumed stationary target.
    """
    rs_conf = RealsenseConfig()
    app_conf = load_yaml_from_file("example_config.yaml", ApplicationConfiguration)

    source = RealsenseFramesetSource(rs_conf)
    detector = LightningTargetDetector.from_weights_checkpoint(app_conf.detector)

    n = 0
    pos_sum: npt.NDArray[np.float64] = np.zeros((3,), dtype=np.float64)
    pos_sqr_sum: npt.NDArray[np.float64] = np.zeros((3,), dtype=np.float64)

    with torch.no_grad():
        while True:

            frameset = source.wait_for_frames()
            (detected_targets,) = detector.detect_targets([frameset])
            measurements = CameraRelativeDetectedTargetSet.from_detected_rectangles(
                frameset, detected_targets
            )

            for measurement in measurements.positions:
                n += 1
                pos_sum += np.array(measurement.position.as_tuple())
                pos_sqr_sum += np.array([x ** 2 for x in measurement.position.as_tuple()])
                if n == 20:
                    print(f"Position Mean: {(pos_sum / n).tolist()}")
                    print(f"Position Variance: {(pos_sqr_sum / n - (pos_sum / n) ** 2).tolist()}")
                    n = 0
                    pos_sum = np.zeros_like(pos_sum)
                    pos_sqr_sum = np.zeros_like(pos_sqr_sum)


if __name__ == "__main__":
    main()
