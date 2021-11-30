from pytest import approx

from project_otto.frames import WorldFrame
from project_otto.spatial import Position, Vector
from project_otto.target_selection import DistanceRule, NearExistingAimLocationRule, Rule, Target

distance_rule: Rule = DistanceRule()
rotation_rule: Rule = NearExistingAimLocationRule()


def test__init__properties():
    # Given
    position_0 = Position(9, 6, 11, WorldFrame)
    velocity_0 = Vector(3, 9, 3, WorldFrame)
    acceleration_0 = Vector(1, 9, 4, WorldFrame)
    target_0 = Target(position_0, velocity_0, acceleration_0)

    # Then
    assert (
        target_0.position.x == 9
        and target_0.position.y == 6
        and target_0.position.z == 11
        and target_0.velocity.x == 3
        and target_0.velocity.y == 9
        and target_0.velocity.z == 3
        and target_0.acceleration.x == 1
        and target_0.acceleration.y == 9
        and target_0.acceleration.z == 4
    )


def test__eq__equivalent_targets_are_equal():
    # Given
    position_0 = Position(1, 2, 3, WorldFrame)
    velocity_0 = Vector(3, 2, 1, WorldFrame)
    acceleration_0 = Vector(3, 4, 5, WorldFrame)
    target_0 = Target(position_0, velocity_0, acceleration_0)

    position_1 = Position(1.0, 2.0, 3.0, WorldFrame)
    velocity_1 = Vector(3.0, 2.0, 1.0, WorldFrame)
    acceleration_1 = Vector(3.0, 4.0, 5.0, WorldFrame)
    target_1 = Target(position_1, velocity_1, acceleration_1)

    # Then
    assert target_0 == target_1


def test__rotation_rule__correct_score():
    # Given
    position_0 = Position(8, 6, 11, WorldFrame)
    velocity_0 = Vector(1, 2, 3, WorldFrame)
    acceleration_0 = Vector(8, 9, 10, WorldFrame)
    target_0 = Target(position_0, velocity_0, acceleration_0)
    position_1 = Position(-1, 0, 0, WorldFrame)
    velocity_1 = Vector(1, 2, 3, WorldFrame)
    acceleration_1 = Vector(8, 9, 10, WorldFrame)
    target_1 = Target(position_1, velocity_1, acceleration_1)

    # When
    target_0_rotation_score = rotation_rule.get_score(target_0)
    target_1_rotation_score = rotation_rule.get_score(target_1)

    # Then
    assert target_0_rotation_score == approx(31.912, abs=1e-3) and target_1_rotation_score == 100


def test__distance_rule__correct_score():
    # Given
    position_0 = Position(4, 6, 4, WorldFrame)
    velocity_0 = Vector(1, 2, 3, WorldFrame)
    acceleration_0 = Vector(8, 9, 10, WorldFrame)
    target_0 = Target(position_0, velocity_0, acceleration_0)

    position_1 = Position(1.0, 2.0, 3.0, WorldFrame)
    velocity_1 = Vector(3.0, 2.0, 1.0, WorldFrame)
    acceleration_1 = Vector(3.0, 4.0, 5.0, WorldFrame)
    target_1 = Target(position_1, velocity_1, acceleration_1)

    # When
    target_0_distance_score = distance_rule.get_score(target_0)
    target_1_distance_score = distance_rule.get_score(target_1)

    # Then
    assert target_0_distance_score is None and target_1_distance_score == approx(74.833, abs=1e-3)


def test__distance_and_rotation_rule__easy_targets_have_lower_score():
    # Given
    position_0 = Position(1, 2, 1, WorldFrame)
    velocity_0 = Vector(1, 2, 3, WorldFrame)
    acceleration_0 = Vector(2, 3, 1, WorldFrame)
    target_0 = Target(position_0, velocity_0, acceleration_0)

    # When
    position_1 = Position(-5, 0, 0, WorldFrame)
    velocity_1 = Vector(1, 2, 3, WorldFrame)
    acceleration_1 = Vector(2, 3, 1, WorldFrame)
    target_1 = Target(position_1, velocity_1, acceleration_1)
    target_0_distance_score = distance_rule.get_score(target_0)
    target_1_distance_score = distance_rule.get_score(target_1)
    target_0_rotation_score = rotation_rule.get_score(target_0)
    target_1_rotation_score = rotation_rule.get_score(target_1)

    # Then
    assert (
        target_0_distance_score is not None
        and target_1_distance_score is not None
        and target_0_distance_score < target_1_distance_score
        and target_0_rotation_score is not None
        and target_1_rotation_score is not None
        and target_0_rotation_score < target_1_rotation_score
    )


def test__invalid_target_for_distance_rule_is_invalid():
    # Given
    position_0 = Position(5, 5, 5, WorldFrame)
    velocity_0 = Vector(1, 2, 3, WorldFrame)
    acceleration_0 = Vector(2, 3, 1, WorldFrame)
    target_0 = Target(position_0, velocity_0, acceleration_0)

    # When
    target_0_distance_score = distance_rule.get_score(target_0)

    # Then
    assert target_0_distance_score is None
