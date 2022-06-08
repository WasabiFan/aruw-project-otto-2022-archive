import logging
import math

import numpy as np

from project_otto.frames import ChassisOrientedTurretBaseFrame, WorldFrame
from project_otto.spatial import Position, Vector
from project_otto.transform_providers import (
    WorldFrameToChassisOrientedTurretBaseFrameTransformProvider,
)

from ._config import TurretAngleLimitsConfiguration


def in_yaw_range(
    provider: WorldFrameToChassisOrientedTurretBaseFrameTransformProvider,
    target_pos: Position[WorldFrame],
    conf: TurretAngleLimitsConfiguration,
) -> bool:
    """
    Returns whether or not the position of a target is within the allowed yaw range of the turret.

    If any limits are "None," there are no range limits and function returns True

        Args:
        transform_provider: transform provider of a
            WorldFrameToChassisOrientedTurretBaseFrameTransform
        target_pos: Position of the target to be assesed, in WorldFrame
        conf: TurretAngleLimitsConfiguration

        Returns:
            whether or not the position of a target is within the allowed yaw range of the turret.
    """
    if conf.min_yaw is not None and conf.max_yaw is not None:
        min_yaw = math.radians(conf.min_yaw)
        max_yaw = math.radians(conf.max_yaw)
        new_target_pos = (
            provider.world_frame_to_chassis_oriented_turret_base_frame_transform.apply_to_position(
                target_pos
            )
        )
        target_vector = Vector.from_values(
            new_target_pos.as_tuple(), ChassisOrientedTurretBaseFrame
        )
        if target_vector.x == 0 and target_vector.y == 0:
            logging.warning("Attempted to get angle of target at the same position as turret.")
        angle = np.arctan2(target_vector.y, target_vector.x)
        if angle < 0:
            angle += 2 * math.pi  # wrap angle 0-2pi rad
        if min_yaw > max_yaw:
            return angle >= min_yaw or angle <= max_yaw
        else:
            return min_yaw <= angle <= max_yaw
    else:
        return True


def in_pitch_range(
    transform_provider: WorldFrameToChassisOrientedTurretBaseFrameTransformProvider,
    target_pos: Position[WorldFrame],
    conf: TurretAngleLimitsConfiguration,
) -> bool:
    """
    Returns whether or not the position of a target is within the allowed pitch range of the turret.

    If any limits are "None," there are no range limits and function returns True

        Args:
        transform_provider: transform provider of a
            WorldFrameToChassisOrientedTurretBaseFrameTransform
        target_pos: Position of the target to be assesed, in WorldFrame
        conf: TurretAngleLimitsConfiguration

        Returns:
            whether or not the position of a target is within the allowed yaw range of the turret.
    """
    if conf.min_pitch is not None and conf.max_pitch is not None:
        min_pitch = math.radians(conf.min_pitch)
        max_pitch = math.radians(conf.max_pitch)
        new_target_pos = transform_provider.world_frame_to_chassis_oriented_turret_base_frame_transform.apply_to_position(  # noqa: E501
            target_pos
        )
        target_vector = Vector.from_values(
            new_target_pos.as_tuple(), ChassisOrientedTurretBaseFrame
        )
        if target_vector.x == 0 and target_vector.z == 0:
            logging.warning("Attempted to get angle of target at the same position as turret.")
        angle = np.arctan2(
            -target_vector.z, math.hypot(target_vector.x, target_vector.y)
        )  # the z is negative to account for RHR in our defined coordinate system
        if angle < 0:
            angle += 2 * math.pi  # wrap angle 0-2pi rad
        if min_pitch > max_pitch:
            return angle >= min_pitch or angle <= max_pitch
        else:
            return min_pitch <= angle <= max_pitch
    else:
        return True
