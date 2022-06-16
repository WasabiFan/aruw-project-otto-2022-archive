from project_otto.frames import (
    ChassisOdometryReferencePointFrame,
    ChassisOrientedTurretBaseFrame,
    WorldFrame,
)
from project_otto.spatial import Position, Transform

from ._config import SentryBaseRejectionConfiguration


def is_base(
    target_pos: Position[WorldFrame],
    sentry_conf: SentryBaseRejectionConfiguration,
    odom_ref_to_turret_base_transform: Transform[
        ChassisOdometryReferencePointFrame, ChassisOrientedTurretBaseFrame
    ],
) -> bool:
    """
    Returns true if the target is within the elevation bounds for a base plate.

    Hack for RMUL 2022, only intended for Sentry robot.

        Args:
        target_pos: Position of the target to be assesed, in WorldFrame
        sentry_conf: SentryBaseRejectionConfiguration
        odom_ref_to_turret_base_transform: Transform used to "undo" z-translation
    """
    target_elevation = target_pos.z + sentry_conf.rail_height - sentry_conf.odom_to_rail_height
    target_elevation -= odom_ref_to_turret_base_transform.translation.z
    return sentry_conf.base_plate_height_min < target_elevation < sentry_conf.base_plate_height_max
