from typing import List

import pytest

from project_otto.frames import WorldFrame
from project_otto.robomaster import TeamColor
from project_otto.robot_tracking import TargetGrouper
from project_otto.spatial import Position
from project_otto.target_detector import DetectedTargetPosition


@pytest.mark.parametrize(
    "us, them", [(TeamColor.RED, TeamColor.BLUE), (TeamColor.BLUE, TeamColor.RED)]
)
def test__group_targets__only_enemy(us: TeamColor, them: TeamColor):
    # Given
    us_targets: List[DetectedTargetPosition[WorldFrame]] = [
        DetectedTargetPosition(1.0, us, Position(1.0, 2.0, 3.0)),
        DetectedTargetPosition(1.0, us, Position(3.0, 2.0, 1.0)),
    ]

    them_targets: List[DetectedTargetPosition[WorldFrame]] = [
        DetectedTargetPosition(1.0, them, Position(3.0, 2.0, 1.0)),
        DetectedTargetPosition(1.0, them, Position(2.0, 1.0, 3.0)),
        DetectedTargetPosition(1.0, them, Position(3.0, 2.0, 1.0)),
    ]

    targets = us_targets + them_targets

    grouper: TargetGrouper[WorldFrame] = TargetGrouper(
        min_radius=0.1, max_radius=1.0, enemy_color=them
    )

    # Then
    assert set(grouper.group_targets(targets)) == set([x.position for x in them_targets])


@pytest.mark.parametrize(
    "us, them", [(TeamColor.RED, TeamColor.BLUE), (TeamColor.BLUE, TeamColor.RED)]
)
def test__group_targets__splits_gt_max_radius(us: TeamColor, them: TeamColor):
    # Given
    us_targets: List[DetectedTargetPosition[WorldFrame]] = [
        DetectedTargetPosition(1.0, us, Position(3.0, 2.0, 1.0)),
        DetectedTargetPosition(1.0, us, Position(2.0, 1.0, 3.0)),
        DetectedTargetPosition(1.0, us, Position(3.0, 2.0, 1.0)),
    ]

    them_targets: List[DetectedTargetPosition[WorldFrame]] = [
        DetectedTargetPosition(1.0, them, Position(1.0, 2.0, 3.0)),
        DetectedTargetPosition(1.0, them, Position(3.0, 2.0, 1.0)),
    ]

    targets = us_targets + them_targets

    grouper: TargetGrouper[WorldFrame] = TargetGrouper(
        min_radius=0.1, max_radius=1.0, enemy_color=them
    )

    # Then
    assert set(grouper.group_targets(targets)) == set([x.position for x in them_targets])


@pytest.mark.parametrize(
    "us, them", [(TeamColor.RED, TeamColor.BLUE), (TeamColor.BLUE, TeamColor.RED)]
)
def test__group_targets__splits_lt_min_radius(us: TeamColor, them: TeamColor):
    # Given
    us_targets: List[DetectedTargetPosition[WorldFrame]] = [
        DetectedTargetPosition(1.0, us, Position(3.0, 2.0, 1.0)),
        DetectedTargetPosition(1.0, us, Position(2.0, 1.0, 3.0)),
        DetectedTargetPosition(1.0, us, Position(3.0, 2.0, 1.0)),
    ]

    them_targets: List[DetectedTargetPosition[WorldFrame]] = [
        DetectedTargetPosition(1.0, them, Position(1.0, 2.0, 3.0)),
        DetectedTargetPosition(1.0, them, Position(1.0, 2.01, 3.0)),
    ]

    targets = us_targets + them_targets

    grouper: TargetGrouper[WorldFrame] = TargetGrouper(
        min_radius=0.1, max_radius=1.0, enemy_color=them
    )

    # Then
    assert set(grouper.group_targets(targets)) == set([x.position for x in them_targets])


@pytest.mark.parametrize(
    "us, them", [(TeamColor.RED, TeamColor.BLUE), (TeamColor.BLUE, TeamColor.RED)]
)
def test__group_targets__means_satisfying_pair(us: TeamColor, them: TeamColor):
    # Given

    a: Position[WorldFrame] = Position(3.0, 2.0, 1.0)
    b: Position[WorldFrame] = Position(3.0, 2.0, 1.5)
    c: Position[WorldFrame] = Position(10.0, 20.0, 30.0)

    us_targets: List[DetectedTargetPosition[WorldFrame]] = [
        DetectedTargetPosition(1.0, us, Position(1.0, 2.0, 3.0)),
        DetectedTargetPosition(1.0, us, Position(1.0, 2.0, 3.0)),
    ]

    them_targets: List[DetectedTargetPosition[WorldFrame]] = [
        DetectedTargetPosition(1.0, them, a),
        DetectedTargetPosition(1.0, them, b),
        DetectedTargetPosition(1.0, them, c),
    ]

    targets = us_targets + them_targets

    grouper: TargetGrouper[WorldFrame] = TargetGrouper(
        min_radius=0.1, max_radius=1.0, enemy_color=them
    )

    # Then
    assert set(grouper.group_targets(targets)) == set([Position.mean(a, b), c])


@pytest.mark.parametrize(
    "us, them", [(TeamColor.RED, TeamColor.BLUE), (TeamColor.BLUE, TeamColor.RED)]
)
def test__group_targets__means_only_one_satisfying_pair(us: TeamColor, them: TeamColor):
    # Given

    a: Position[WorldFrame] = Position(3.0, 2.0, 1.0)
    b: Position[WorldFrame] = Position(3.0, 2.0, 1.5)
    c: Position[WorldFrame] = Position(3.2, 2.0, 1.0)

    us_targets: List[DetectedTargetPosition[WorldFrame]] = [
        DetectedTargetPosition(1.0, us, Position(1.0, 2.0, 3.0)),
        DetectedTargetPosition(1.0, us, Position(1.0, 2.0, 3.0)),
    ]

    them_targets: List[DetectedTargetPosition[WorldFrame]] = [
        DetectedTargetPosition(1.0, them, a),
        DetectedTargetPosition(1.0, them, b),
        DetectedTargetPosition(1.0, them, c),
    ]

    targets = us_targets + them_targets

    grouper: TargetGrouper[WorldFrame] = TargetGrouper(
        min_radius=0.1, max_radius=1.0, enemy_color=them
    )

    # Then
    assert (
        set(grouper.group_targets(targets)) == set([Position.mean(a, b), c])
        or set(grouper.group_targets(targets)) == set([Position.mean(a, c), b])
        or set(grouper.group_targets(targets)) == set([Position.mean(b, c), a])
    )


@pytest.mark.parametrize(
    "us, them", [(TeamColor.RED, TeamColor.BLUE), (TeamColor.BLUE, TeamColor.RED)]
)
def test__group_targets__means_two_satisfying_pairs(us: TeamColor, them: TeamColor):
    # Given

    a: Position[WorldFrame] = Position(3.0, 2.0, 1.0)
    b: Position[WorldFrame] = Position(3.0, 2.0, 1.5)
    c: Position[WorldFrame] = Position(10.2, 2.0, 1.0)
    d: Position[WorldFrame] = Position(10.6, 2.0, 1.0)

    us_targets: List[DetectedTargetPosition[WorldFrame]] = [
        DetectedTargetPosition(1.0, us, Position(1.0, 2.0, 3.0)),
        DetectedTargetPosition(1.0, us, Position(1.0, 2.0, 3.0)),
    ]

    them_targets: List[DetectedTargetPosition[WorldFrame]] = [
        DetectedTargetPosition(1.0, them, a),
        DetectedTargetPosition(1.0, them, b),
        DetectedTargetPosition(1.0, them, c),
        DetectedTargetPosition(1.0, them, d),
    ]

    targets = us_targets + them_targets

    grouper: TargetGrouper[WorldFrame] = TargetGrouper(
        min_radius=0.1, max_radius=1.0, enemy_color=them
    )

    # Then
    assert set(grouper.group_targets(targets)) == set([Position.mean(a, b), Position.mean(c, d)])
