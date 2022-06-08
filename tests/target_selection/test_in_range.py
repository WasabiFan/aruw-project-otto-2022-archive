from typing import Tuple

import pytest

from project_otto.frames import ChassisOrientedTurretBaseFrame, WorldFrame
from project_otto.spatial import Orientation, Position, Transform
from project_otto.target_selection import (
    TurretAngleLimitsConfiguration,
    in_pitch_range,
    in_yaw_range,
)

ThreeFloatTuple = Tuple[float, float, float]


class DummyTransformProvider:
    def __init__(self, artificial_robot_pos: ThreeFloatTuple):
        self.world_frame_to_chassis_oriented_turret_base_frame_transform = Transform[
            WorldFrame, ChassisOrientedTurretBaseFrame
        ](Position[WorldFrame](*artificial_robot_pos), Orientation[WorldFrame](1, 0, 0, 0))

    world_frame_to_chassis_oriented_turret_base_frame_transform: Transform[
        WorldFrame, ChassisOrientedTurretBaseFrame
    ]


@pytest.mark.parametrize(
    "artificial_robot_pos, target_position, min_yaw, max_yaw, expected_result",
    [
        ((0, 0, 0), (1, 0, 0), 350, 10, True),  # directly "forward"
        ((0, 0, 0), (1, 0, 0), 10, 350, False),  # max/min swapped
        ((0, 0, 0), (0, 0, 0), 350, 10, True),  # directly below/above/on sentry (z not considered)
        ((0, 0, 0), (1, 1, 0), 0, 90, True),
        ((0, 0, 0), (1, -1, 0), 270, 0, True),
        ((0, 0, 0), (-1, 1, 0), 95, 175, True),
        ((0, 0, 0), (-1, -1, 0), 185, 270, True),
        ((0, 0, 0), (-1, -1, 0), 180, 269, True),
        ((0, 0, 0), (-1, -1, 0), 270, 180, False),
        ((0, 0, 0), (-1, -1, 0), 180, 270, True),
        ((0, 0, 0), (-999, -1, 0), 179, 190, True),
        ((0, 0, 0), (1, 0, 0), None, None, True),
        ((0, 0, 0), (1, 0, 0), None, 0, True),
        ((0, 0, 0), (1, 0, 0), 5, None, True),
    ],
)
def test__in_yaw_range__is_correct(
    artificial_robot_pos: ThreeFloatTuple,
    target_position: ThreeFloatTuple,
    min_yaw: float,
    max_yaw: float,
    expected_result: bool,
):
    # Given
    world_frame_to_chassis_oriented_turret_base_frame_transform_provider = DummyTransformProvider(
        artificial_robot_pos
    )
    target_pos = Position.from_values(target_position, WorldFrame)
    conf = TurretAngleLimitsConfiguration(min_yaw, max_yaw, 0, 0)
    # When
    in_range = in_yaw_range(
        world_frame_to_chassis_oriented_turret_base_frame_transform_provider, target_pos, conf
    )

    # Then
    assert in_range == expected_result


@pytest.mark.parametrize(
    "artificial_robot_pos, target_position, min_pitch, max_pitch, expected_result",
    [
        ((0, 0, 0), (0, 0, 0), 0, 90, True),  # same as self
        ((0, 0, 0), (1, 0, 0), 0, 90, True),
        ((0, 0, 0), (100, 0, -0.1), 0, 20, True),
        ((0, 0, 0), (1, 0, 1), 0, 30, False),
        ((0, 0, 12), (100, 0, 11), 0, 55, True),
        ((0, 0, 0), (999, 0, -10), 20, 0, False),
        ((0, 0, 0), (100, 0, -2), 270, 20, True),
        ((0, 0, 0), (100, 0, 2), 270, 20, True),
        ((0, 0, 0), (0, 1, 0), 0, 90, True),
        ((0, 0, 0), (1, 0, 0), None, None, True),
        ((0, 0, 0), (1, 0, 0), None, 0, True),
        ((0, 0, 0), (1, 0, 0), 5, None, True),
    ],
)
def test__in_pitch_range__is_correct(
    artificial_robot_pos: ThreeFloatTuple,
    target_position: ThreeFloatTuple,
    min_pitch: float,
    max_pitch: float,
    expected_result: bool,
):
    # Given
    world_frame_to_chassis_oriented_turret_base_frame_transform_provider = DummyTransformProvider(
        artificial_robot_pos
    )
    target_pos = Position.from_values(target_position, WorldFrame)
    conf = TurretAngleLimitsConfiguration(0, 0, min_pitch, max_pitch)

    # When
    in_range = in_pitch_range(
        world_frame_to_chassis_oriented_turret_base_frame_transform_provider, target_pos, conf
    )

    # Then
    assert in_range == expected_result


@pytest.mark.parametrize(
    "min_yaw, max_yaw, min_pitch, max_pitch, exc_string",
    [
        (-1, 0, 0, 0, "min_yaw should be in range [0, 360), got -1"),
        (360, 0, 0, 0, "min_yaw should be in range [0, 360), got 360"),
        (0, -1, 0, 0, "max_yaw should be in range [0, 360), got -1"),
        (0, 360, 0, 0, "max_yaw should be in range [0, 360), got 360"),
        (0, 0, -1, 0, "min_pitch should be in range [0, 90] U [270, 360), got -1"),
        (0, 0, 360, 0, "min_pitch should be in range [0, 90] U [270, 360), got 360"),
        (0, 0, 0, -1, "max_pitch should be in range [0, 90] U [270, 360), got -1"),
        (0, 0, 0, 360, "max_pitch should be in range [0, 90] U [270, 360), got 360"),
        (0, 0, 200, 0, "min_pitch should be in range [0, 90] U [270, 360), got 200"),
        (0, 0, 0, 200, "max_pitch should be in range [0, 90] U [270, 360), got 200"),
    ],
)
def test__config_raises_error(
    min_yaw: float, max_yaw: float, min_pitch: float, max_pitch: float, exc_string: str
):
    # When
    with pytest.raises(ValueError) as exc_info:
        _ = TurretAngleLimitsConfiguration(min_yaw, max_yaw, min_pitch, max_pitch)

    # Then
    assert str(exc_info.value) == exc_string
