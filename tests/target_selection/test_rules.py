from dataclasses import dataclass

from project_otto.frames import LauncherFrame, WorldFrame
from project_otto.spatial import MeasuredPosition, Orientation, Position, Transform, Vector
from project_otto.target_selection import (
    IdentityRule,
    TurretDistanceRule,
    TurretRotationDifferenceRule,
)
from project_otto.target_tracker import TrackedTarget
from project_otto.timestamps import JetsonTimestamp
from tests._test_utils import approx


class DummyTrackedTarget(TrackedTarget):
    _position: Position[WorldFrame]

    def __init__(self, initial_position: Position[WorldFrame]):
        self._position = initial_position

    @property
    def latest_estimated_position(self) -> Position[WorldFrame]:
        return self._position

    def extrapolate_position(self, timestamp: JetsonTimestamp) -> Position[WorldFrame]:
        raise NotImplementedError()

    def update_from_new_position_measurement(
        self, measurement: MeasuredPosition[WorldFrame], timestamp: JetsonTimestamp
    ):
        raise NotImplementedError()

    def update_from_extrapolation(self, timestamp: JetsonTimestamp):
        raise NotImplementedError()


@dataclass
class TestTransformProvider:
    __test__ = False

    def __init__(self, turret_position: Position[WorldFrame]):
        self.world_frame_to_launcher_frame_transform = Transform(
            turret_position, Orientation[WorldFrame].of_identity()
        )

    world_frame_to_launcher_frame_transform: Transform[WorldFrame, LauncherFrame]


def test__rotation_rule__correct_score():
    # Given
    our_position = Position[WorldFrame](2, 3, 4)

    position_0 = our_position + Vector(8, 6, 11)
    target_0 = DummyTrackedTarget(position_0)
    position_1 = our_position + Vector(0, 1, 0)
    target_1 = DummyTrackedTarget(position_1)

    transform_provider = TestTransformProvider(our_position)

    # When
    rotation_rule = TurretRotationDifferenceRule(transform_provider)
    target_0_rotation_score = rotation_rule.get_score(target_0)
    target_1_rotation_score = rotation_rule.get_score(target_1)

    # Then
    assert target_0_rotation_score == approx(31.912, abs=1e-3) and target_1_rotation_score == 50


def test__distance_rule__correct_score():
    # Given
    our_position = Position[WorldFrame](2, 3, 4)

    position_0 = our_position + Vector(4, 6, 4)
    target_0 = DummyTrackedTarget(position_0)

    position_1 = our_position + Vector(1.0, 2.0, 3.0)
    target_1 = DummyTrackedTarget(position_1)

    transform_provider = TestTransformProvider(our_position)

    # When
    distance_rule = TurretDistanceRule(5, transform_provider)
    target_0_distance_score = distance_rule.get_score(target_0)
    target_1_distance_score = distance_rule.get_score(target_1)

    # Then
    assert target_0_distance_score is None and target_1_distance_score == approx(74.833, abs=1e-3)


def test__distance_and_rotation_rule__easy_targets_have_lower_score():
    # Given
    our_position = Position[WorldFrame](2, 3, 4)

    position_0 = our_position + Vector(1, 2, 1)
    target_0 = DummyTrackedTarget(position_0)

    transform_provider = TestTransformProvider(our_position)

    # When
    position_1 = our_position + Vector(-5, 0, 0)
    target_1 = DummyTrackedTarget(position_1)
    distance_rule = TurretDistanceRule(5, transform_provider)
    rotation_rule = TurretRotationDifferenceRule(transform_provider)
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


def test__distance_rule__distance_above_max_distance_is_rejected():
    # Given
    our_position = Position[WorldFrame](0, 0, 0)

    position_0 = our_position + Vector(5, 5, 5)
    target_0 = DummyTrackedTarget(position_0)

    transform_provider = TestTransformProvider(our_position)

    # When
    distance_rule = TurretDistanceRule(5, transform_provider)
    target_0_distance_score = distance_rule.get_score(target_0)

    # Then
    assert target_0_distance_score is None


def test__distance_rule__target_at_robot_position_gets_zero_score():
    # Given
    our_position = Position[WorldFrame](5, 5, 5)

    position_0 = our_position + Vector(0, 0, 0)
    target_0 = DummyTrackedTarget(position_0)

    transform_provider = TestTransformProvider(our_position)

    # When
    distance_rule = TurretDistanceRule(5, transform_provider)
    target_0_distance_score = distance_rule.get_score(target_0)

    # Then
    assert target_0_distance_score == 0


def test__rotation_rule__target_at_robot_position_gets_zero_score():
    # Given
    our_position = Position[WorldFrame](5, 5, 5)

    position_0 = our_position + Vector(0, 0, 0)
    target_0 = DummyTrackedTarget(position_0)

    transform_provider = TestTransformProvider(our_position)

    # When
    distance_rule = TurretRotationDifferenceRule(transform_provider)
    target_0_distance_score = distance_rule.get_score(target_0)

    # Then
    assert target_0_distance_score == 0


def test__identity_rule__none_always_gets_one_score():
    # Given
    target_0 = DummyTrackedTarget(Position[WorldFrame](5, 5, 5))
    target_1 = DummyTrackedTarget(Position[WorldFrame](10, 5, 5))

    # When
    identity_rule = IdentityRule(None)

    # Then
    assert identity_rule.get_score(target_0) == 1 and identity_rule.get_score(target_1) == 1


def test__identity_rule__different_robot_gets_score_one():
    # Given
    target_0 = DummyTrackedTarget(Position[WorldFrame](5, 5, 5))
    target_1 = DummyTrackedTarget(Position[WorldFrame](10, 5, 5))

    # When
    identity_rule = IdentityRule(target_0)

    # Then
    assert identity_rule.get_score(target_1) == 1


def test__identity_rule__same_robot_gets_zero_score():
    # Given
    target_0 = DummyTrackedTarget(Position[WorldFrame](5, 5, 5))

    # When
    identity_rule = IdentityRule(target_0)

    # Then
    assert identity_rule.get_score(target_0) == 0
