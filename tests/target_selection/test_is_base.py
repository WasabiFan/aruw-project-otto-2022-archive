from project_otto.frames import (
    ChassisOdometryReferencePointFrame,
    ChassisOrientedTurretBaseFrame,
    WorldFrame,
)
from project_otto.spatial import Orientation, Position, Transform
from project_otto.target_selection import SentryBaseRejectionConfiguration, is_base


def test__is_base_sentry__allows_ground_robots():
    # Given
    sentry_height_config = SentryBaseRejectionConfiguration(0.35, 0.5, 1.3, 0.2)
    odom_ref_to_turret_base_transform = Transform[
        ChassisOdometryReferencePointFrame, ChassisOrientedTurretBaseFrame
    ](
        Position.from_values((0, 0, 0.1), ChassisOdometryReferencePointFrame),
        Orientation.from_values((1, 0, 0, 0), ChassisOdometryReferencePointFrame),
    )

    # 85cm under the odometry point = 115cm under the rail = 15cm above the ground
    z = -0.85
    target_position = Position.from_values((0, 0, z), WorldFrame)

    # When
    target_is_base = is_base(
        target_position, sentry_height_config, odom_ref_to_turret_base_transform
    )

    # Then
    assert not target_is_base


def test__is_base_sentry__rejects_plates_in_band():
    # Given
    sentry_height_config = SentryBaseRejectionConfiguration(0.35, 0.5, 1.3, 0.2)
    odom_ref_to_turret_base_transform = Transform[
        ChassisOdometryReferencePointFrame, ChassisOrientedTurretBaseFrame
    ](
        Position.from_values((0, 0, 0.1), ChassisOdometryReferencePointFrame),
        Orientation.from_values((1, 0, 0, 0), ChassisOdometryReferencePointFrame),
    )

    # 55cm under the odometry point = 85cm under the rail = 45cm above the ground
    z = -0.55
    target_position = Position.from_values((0, 0, z), WorldFrame)

    # When
    target_is_base = is_base(
        target_position, sentry_height_config, odom_ref_to_turret_base_transform
    )

    # Then
    assert target_is_base
