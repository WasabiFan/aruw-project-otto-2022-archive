from math import sqrt
from typing import Any, List, Optional, Set, Tuple, TypeVar

import numpy as np
import numpy.typing as npt

from project_otto.frames import ColorCameraFrame, WorldFrame
from project_otto.geometry.point import IntPoint
from project_otto.image import Frameset
from project_otto.robomaster import TeamColor
from project_otto.robot_clustering import PlateOrbit
from project_otto.spatial import Position, Transform, Vector
from project_otto.target_detector import DetectedTargetRegion
from project_otto.target_tracker import OpenCVKalmanTrackedTarget, TrackedTarget

from ._config import DebugRendererConfiguration
from ._draw_utils import COLORS, draw_line, draw_point, draw_rectangle, draw_text

AnyTrackedTarget = TypeVar("AnyTrackedTarget", bound="TrackedTarget")


class DebugRenderer:
    """
    A class to draw debug images on a frame.

    Args:
        config: The configuration settings.
        camera_frame: The frame that this class draws on.
        world_to_camera_transform: The world to camera relative frame transformation.
        chassis_position: The current chassis position.
    """

    def __init__(
        self,
        config: DebugRendererConfiguration,
        camera_frame: Frameset[ColorCameraFrame, Any],
        world_to_camera_transform: Transform[WorldFrame, ColorCameraFrame],
        chassis_position: Position[WorldFrame],
    ):
        self._config = config

        self.camera_frame = camera_frame
        self.perspective_debug_frame = camera_frame.color.copy()
        self.top_down_debug_frame = np.zeros_like(self.perspective_debug_frame)

        self.world_to_camera_transform = world_to_camera_transform
        self.chassis_position = chassis_position

    @property
    def combo_frame(self) -> npt.NDArray[np.uint8]:
        """
        The horizontally stacked POV debug frame and top down debug frame.
        """
        combo_frame: npt.NDArray[np.uint8] = np.hstack(
            (self.perspective_debug_frame, self.top_down_debug_frame)
        )
        return combo_frame

    def render_detected_plates(self, plates: Set[DetectedTargetRegion]):
        """
        Renders detected rectangles on the frame.

        Args:
            plates: A set of detected rectangles.
        """
        for target in plates:
            if target.color == TeamColor.RED:
                draw_rectangle(self.perspective_debug_frame, target.rectangle, COLORS.RED)
            else:
                draw_rectangle(self.perspective_debug_frame, target.rectangle, COLORS.BLUE)

    def render_rejected_detected_plates(self, rejected_plates: Set[DetectedTargetRegion]):
        """
        Renders rectangles on the frame, marking them as "bad".

        Args:
            rejected_plates: A set of detected rectangles.
        """
        for target in rejected_plates:
            # TODO: draw colored corner points rather than black rectangles
            draw_rectangle(self.perspective_debug_frame, target.rectangle, COLORS.BLACK)

    def render_estimated_target_positions(
        self,
        estimations: List[AnyTrackedTarget],
        is_robot: bool,
    ):
        """
        Renders our estimates of where plates are on the POV and top down frame.

        Args:
            estimations: The list of target estimates.
            is_robot: True if rendering robot data, False otherwise
        """
        self._pov_render_estimated_target_positions(estimations, is_robot)
        self._top_down_render_estimated_target_positions(estimations, is_robot)

    def render_identities(
        self,
        estimations: List[AnyTrackedTarget],
        selected_instance_id: Optional[int],
        is_active_aim_target: bool,
        is_robot: bool,
    ):
        """
        Renders instance IDs on the POV and top down frame.

        Args:
            estimations: The list of target estimates.
            selected_instance_id: ID of selected target
            is_active_aim_target: True if this target is being aimed at
            is_robot: True if given targets are robots, False otherwise
        """
        self._pov_render_identities(
            estimations,
            selected_instance_id,
            is_active_aim_target,
            is_robot,
        )
        self._top_down_render_identities(
            estimations,
            selected_instance_id,
            is_active_aim_target,
            is_robot,
        )

    def render_estimate_uncertainties(
        self,
        estimations: List[OpenCVKalmanTrackedTarget],
    ):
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
                self.perspective_debug_frame,
                f"{x_var:.2f}, {y_var:.2f}, {z_var:.2f}",
                self.camera_frame.position_to_point(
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
                self.perspective_debug_frame,
                f"Err: {total:.2f}",
                self.camera_frame.position_to_point(
                    self.world_to_camera_transform.apply_to_position(
                        estimate.latest_estimated_position
                    )
                ),
                offset=(10, -10),
                color=COLORS.WHITE,
                outline_color=COLORS.BLACK,
                outline_thickness=3,
            )

    def render_estimated_plate_velocities(
        self,
        estimations: List[AnyTrackedTarget],
    ):
        """
        Renders our estimates of plate velocities on the POV frame and top down frame.

        Renders the velocity as an arrow.

        Args:
            estimations: The list of target estimates.
        """
        self._pov_render_estimated_plate_velocities(estimations)
        self._top_down_render_estimated_plate_velocities(estimations)

    def render_plate_selector_scores(
        self,
        scores: List[Tuple[AnyTrackedTarget, Optional[float]]],
    ):
        """
        Renders numerical target selector scores on a debug image.

        Args:
            scores: A list of tuples of the form (target, score)
        """
        for (target, score) in scores:
            if score is not None:
                draw_text(
                    self.perspective_debug_frame,
                    f"{score:.2f}",
                    self.camera_frame.position_to_point(
                        self.world_to_camera_transform.apply_to_position(
                            target.latest_estimated_position
                        )
                    ),
                    offset=(10, 10),
                    color=COLORS.ORANGE,
                )

    def render_fps(self, fps: float):
        """
        Renders the fps in the top left corner of the image.

        Args:
            fps: the current fps
        """
        draw_text(
            self.perspective_debug_frame,
            f"{fps:.0f}",
            IntPoint(0, 0),
            (20, 40),
            2,
            COLORS.GREEN,
            2,
        )

    def render_self_position(self):
        """
        Plots a point that marks the center of the top down frame.
        """
        height, width, _ = self.top_down_debug_frame.shape
        image_point = IntPoint(round(width / 2), round(height / 2))
        draw_point(self.top_down_debug_frame, image_point, 2, COLORS.WHITE)

    def render_robot_to_plate_radius(self, radius: float, estimations: List[AnyTrackedTarget]):
        """
        Draws a bounding circle around the nearest point on the estimated plate orbit.

        The circle represents our configured area at which plates are considered to be part
        of the robot.

        Args:
            radius: The radius of the bounding circle
            estimations: The list of target estimates.
        """
        scaled_radius_in_pixels = int(radius * self._config.top_down_pixels_per_meter)

        for estimate in estimations:
            if image_point := self._project_position_to_top_down_image(
                estimate.latest_estimated_position
            ):
                self._draw_circle(image_point, scaled_radius_in_pixels, COLORS.MAGENTA, thickness=1)

    def render_robot_plate_orbits(self, plate_orbits: List[PlateOrbit[WorldFrame]]):
        """
        Draws a bounding circle around each target robot.

        The circle represents the estimated path that a target plate will trace.

        Args:
            plate_orbits: The list of estimated plate orbits.
        """
        for orbit in plate_orbits:
            scaled_radius_in_pixels = int(orbit.radius * self._config.top_down_pixels_per_meter)

            if image_point := self._project_position_to_top_down_image(orbit.center):
                self._draw_circle(image_point, scaled_radius_in_pixels, COLORS.WHITE, thickness=2)

    def _draw_circle(self, image_point: IntPoint, radius: int, color: COLORS, thickness: int):
        """
        Draws a circle.
        """
        draw_point(self.top_down_debug_frame, image_point, radius, color, thickness)

    def _pov_render_estimated_target_positions(
        self,
        estimations: List[AnyTrackedTarget],
        is_robot: bool,
    ):
        """
        Renders our estimates of where plates are on the POV frame.
        """
        for estimate in estimations:
            image_point = self.camera_frame.position_to_point(
                self.world_to_camera_transform.apply_to_position(estimate.latest_estimated_position)
            )

            draw_point(
                self.perspective_debug_frame,
                image_point,
                20 if is_robot else 15,
                COLORS.MAGENTA if is_robot else COLORS.GREEN,
            )

    def _pov_render_identities(
        self,
        estimations: List[AnyTrackedTarget],
        selected_instance_id: Optional[int],
        is_active_aim_target: bool,
        is_robot: bool,
    ):
        """
        Renders instance IDs on the POV frame.
        """
        for estimate in estimations:
            if estimate.instance_id == selected_instance_id:
                color = COLORS.ORANGE if is_active_aim_target else COLORS.CYAN
            else:
                color = COLORS.WHITE

            draw_text(
                self.perspective_debug_frame,
                str(estimate.instance_id),
                self.camera_frame.position_to_point(
                    self.world_to_camera_transform.apply_to_position(
                        estimate.latest_estimated_position
                    )
                ),
                offset=(-10, -60) if is_robot else (-30, -30),
                font_scale=3 if is_robot else 2,
                color=color,
                outline_color=COLORS.BLACK,
            )

    def _pov_render_estimated_plate_velocities(
        self,
        estimations: List[AnyTrackedTarget],
    ):
        """
        Renders our estimates of plate velocities on the POV frame.
        """
        for estimate in estimations:
            vector = estimate.latest_estimated_velocity
            new_position = estimate.latest_estimated_position + vector
            draw_line(
                self.perspective_debug_frame,
                self.camera_frame.position_to_point(
                    self.world_to_camera_transform.apply_to_position(
                        estimate.latest_estimated_position
                    )
                ),
                self.camera_frame.position_to_point(
                    self.world_to_camera_transform.apply_to_position(new_position)
                ),
                COLORS.GREEN,
                arrowhead=True,
            )

    def _project_position_to_top_down_image(
        self,
        position: Position[WorldFrame],
    ) -> Optional[IntPoint]:
        """
        Calculates the x, y coordinates of where a given position is relative to the self position.

        """
        self_position_vector = Vector.from_values(
            # Transform our chassis position in world frame to camera frame
            self.world_to_camera_transform.apply_to_position(self.chassis_position).as_tuple()
        )

        # Transform the given target position in world frame to camera frame
        relative_position = (
            self.world_to_camera_transform.apply_to_position(position) - self_position_vector
        )
        # x and y coordinates are flipped as a Position, so we set y as x and x as y to unflip it
        y, x, _ = relative_position.as_tuple()
        height, width, _ = self.top_down_debug_frame.shape

        # x and y directions are in the opposite direction as a Position, so we negate x and y
        top_down_x = round(-x * self._config.top_down_pixels_per_meter + width / 2)
        top_down_y = round(-y * self._config.top_down_pixels_per_meter + height / 2)

        if (0 <= top_down_x < width) and (0 <= top_down_y < height):
            return IntPoint(top_down_x, top_down_y)
        else:
            return None

    def _top_down_render_estimated_target_positions(
        self,
        estimations: List[AnyTrackedTarget],
        is_robot: bool,
    ):
        """
        Renders our estimates of where plates are on the top down frame.
        """
        for estimate in estimations:
            if image_point := self._project_position_to_top_down_image(
                estimate.latest_estimated_position
            ):
                draw_point(
                    self.top_down_debug_frame,
                    image_point,
                    5 if is_robot else 1,
                    COLORS.MAGENTA if is_robot else COLORS.GREEN,
                )

    def _top_down_render_identities(
        self,
        estimations: List[AnyTrackedTarget],
        selected_instance_id: Optional[int],
        is_active_aim_target: bool,
        is_robot: bool,
    ):
        """
        Renders instance IDs on the top down frame.
        """
        for estimate in estimations:
            if image_point := self._project_position_to_top_down_image(
                estimate.latest_estimated_position
            ):
                if estimate.instance_id == selected_instance_id:
                    color = COLORS.ORANGE if is_active_aim_target else COLORS.CYAN
                else:
                    color = COLORS.WHITE

                draw_text(
                    self.top_down_debug_frame,
                    str(estimate.instance_id),
                    image_point,
                    offset=(-10, -60) if is_robot else (-30, -30),
                    font_scale=3 if is_robot else 2,
                    color=color,
                    outline_color=COLORS.BLACK,
                )

    def _top_down_render_estimated_plate_velocities(
        self,
        estimations: List[AnyTrackedTarget],
    ):
        """
        Renders our estimates of plate velocities on the top down frame.
        """
        for estimate in estimations:
            old_position = estimate.latest_estimated_position
            new_position = old_position + estimate.latest_estimated_velocity

            if (vector_start_point := self._project_position_to_top_down_image(old_position)) and (
                vector_end_point := self._project_position_to_top_down_image(new_position)
            ):
                draw_line(
                    self.top_down_debug_frame,
                    vector_start_point,
                    vector_end_point,
                    COLORS.GREEN,
                    arrowhead=True,
                )
