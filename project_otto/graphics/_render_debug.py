from math import sqrt
from typing import Any, List, Optional, Set, Tuple, TypeVar

import numpy as np
import numpy.typing as npt

from project_otto.frames import ColorCameraFrame, WorldFrame
from project_otto.image import Frameset
from project_otto.robomaster import TeamColor
from project_otto.spatial import Transform, Vector
from project_otto.target_detector import DetectedTargetRegion
from project_otto.target_tracker import OpenCVKalmanTrackedTarget, TrackedTarget

from ._draw_utils import COLORS, draw_line, draw_point, draw_rectangle, draw_text

AnyTrackedTarget = TypeVar("AnyTrackedTarget", bound="TrackedTarget")


class DebugRenderer:
    """
    A class to draw debug images on a frame.

    Args:
        frame: the frame that this class draws on
        world_to_camera_transform: the transformation used to convert from world frame to camera
        frame for drawing.
    """

    def __init__(
        self,
        frame: Frameset[ColorCameraFrame, Any],
        world_to_camera_transform: Transform[WorldFrame, ColorCameraFrame],
    ):
        self.frame = frame
        self.world_to_camera_transform = world_to_camera_transform
        self._debug_frame = frame.color.copy()

    @property
    def debug_frame(self) -> npt.NDArray[np.uint8]:
        """
        The color image with debug annotations added.
        """
        return self._debug_frame

    def render_detected_plates(self, plates: Set[DetectedTargetRegion]):
        """
        Renders detected rectangles on the frame.

        Args:
            plates: A set of detected rectangles.
        """
        for target in plates:
            if target.color == TeamColor.RED:
                draw_rectangle(self._debug_frame, target.rectangle, COLORS.RED)
            else:
                draw_rectangle(self._debug_frame, target.rectangle, COLORS.BLUE)

    def render_rejected_detected_plates(self, rejected_plates: Set[DetectedTargetRegion]):
        """
        Renders rectangles on the frame, marking them as "bad".

        Args:
            rejected_plates: A set of detected rectangles.
        """
        for target in rejected_plates:
            # TODO: draw colored corner points rather than black rectangles
            draw_rectangle(self._debug_frame, target.rectangle, COLORS.BLACK)

    def render_estimated_plate_positions(self, estimations: List[AnyTrackedTarget]):
        """
        Renders our estimates of where plates are on the frame.

        Args:
            estimations: The list of target estimates.
        """
        for estimate in estimations:
            draw_point(
                self._debug_frame,
                self.frame.position_to_point(
                    self.world_to_camera_transform.apply_to_position(
                        estimate.latest_estimated_position
                    )
                ),
                15,
                COLORS.GREEN,
            )

    def render_identities(
        self, estimations: List[AnyTrackedTarget], selected_instance_id: Optional[int]
    ):
        """
        Renders instance IDs.

        Args:
            estimations: The list of target estimates.
        """
        for estimate in estimations:
            draw_text(
                self._debug_frame,
                str(estimate.instance_id),
                self.frame.position_to_point(
                    self.world_to_camera_transform.apply_to_position(
                        estimate.latest_estimated_position
                    )
                ),
                offset=(-30, -30),
                font_scale=2,
                color=COLORS.ORANGE
                if estimate.instance_id == selected_instance_id
                else COLORS.WHITE,
                outline_color=COLORS.BLACK,
            )

    def render_estimate_uncertainties(self, estimations: List[OpenCVKalmanTrackedTarget]):
        """
        Renders the variances for each estimated target.

        Args:
            estimations: The list of target estimates.
        """
        for estimate in estimations:
            x_var = estimate.latest_uncertainty.x
            y_var = estimate.latest_uncertainty.y
            z_var = estimate.latest_uncertainty.z
            draw_text(
                self._debug_frame,
                f"{x_var:.2f}, {y_var:.2f}, {z_var:.2f}",
                self.frame.position_to_point(
                    self.world_to_camera_transform.apply_to_position(
                        estimate.latest_estimated_position
                    )
                ),
                offset=(10, 10),
                thickness=2,
                color=COLORS.WHITE,
                outline_color=COLORS.BLACK,
            )
            total = sqrt(x_var + y_var + z_var)
            draw_text(
                self._debug_frame,
                f"Err: {total:.2f}",
                self.frame.position_to_point(
                    self.world_to_camera_transform.apply_to_position(
                        estimate.latest_estimated_position
                    )
                ),
                offset=(10, -10),
                color=COLORS.WHITE,
                outline_color=COLORS.BLACK,
                outline_thickness=3,
            )

    def render_estimated_plate_velocities(self, estimations: List[AnyTrackedTarget]):
        """
        Renders our estimates of plate velocities on the frame.

        Renders each velocity as three arrows in three dimensions.

        Args:
            estimations: The list of target estimates.
        """
        for estimate in estimations:
            vector = estimate.latest_estimated_velocity
            new_x = estimate.latest_estimated_position + Vector[WorldFrame](vector.x, 0, 0)
            new_y = estimate.latest_estimated_position + Vector[WorldFrame](0, vector.y, 0)
            new_z = estimate.latest_estimated_position + Vector[WorldFrame](0, 0, vector.z)
            for pos in (new_x, new_y, new_z):
                draw_line(
                    self._debug_frame,
                    self.frame.position_to_point(
                        self.world_to_camera_transform.apply_to_position(
                            estimate.latest_estimated_position
                        )
                    ),
                    self.frame.position_to_point(
                        self.world_to_camera_transform.apply_to_position(pos)
                    ),
                    COLORS.GREEN,
                    arrowhead=True,
                )

    def render_plate_selector_scores(self, scores: List[Tuple[AnyTrackedTarget, Optional[float]]]):
        """
        Renders numerical target selector scores on a debug image.

        Args:
            scores: A list of tuples of the form (target, score)
        """
        for (target, score) in scores:
            if score is not None:
                draw_text(
                    self._debug_frame,
                    f"{score:.2f}",
                    self.frame.position_to_point(
                        self.world_to_camera_transform.apply_to_position(
                            target.latest_estimated_position
                        )
                    ),
                    offset=(10, 10),
                    color=COLORS.ORANGE,
                )
