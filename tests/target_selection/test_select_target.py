from dataclasses import dataclass

from project_otto.frames import LauncherFrame, WorldFrame
from project_otto.spatial import MeasuredPosition, Position, Transform
from project_otto.target_selection import (
    TargetSelectorConfiguration,
    TurretDistanceRule,
    TurretRotationDifferenceRule,
    select_target,
)
from project_otto.target_tracker import TrackedTarget
from project_otto.timestamps import JetsonTimestamp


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
class NullTransformProvider:
    world_frame_to_launcher_frame_transform = Transform[WorldFrame, LauncherFrame].of_identity()


def test__target_selector__return_none_when_no_valid_target():
    # Given
    config = TargetSelectorConfiguration(
        maximum_score_threshold=None, fire_rate_score_threshold=100.0, max_radius=0.5
    )
    rules = [(TurretDistanceRule(5, NullTransformProvider()), 1)]
    invalid_target1 = DummyTrackedTarget(Position(10, 0, 0))
    invalid_target2 = DummyTrackedTarget(Position(0, 0, 10))

    # When
    selected_target = select_target(config, rules, [invalid_target1, invalid_target2])

    # Then
    assert selected_target is None


def test__target_selector__select_best_target():
    # Given
    config = TargetSelectorConfiguration(
        maximum_score_threshold=None, fire_rate_score_threshold=100.0, max_radius=0.5
    )
    rules = [
        (TurretDistanceRule(5, NullTransformProvider()), 1),
        (TurretRotationDifferenceRule(NullTransformProvider()), 1),
    ]
    best_target = DummyTrackedTarget(Position(2, 1, 0))
    target2 = DummyTrackedTarget(Position(1, 2, 0))
    invalid_target = DummyTrackedTarget(Position(5.1, 0, 0))

    # When
    selected_target = select_target(config, rules, [best_target, target2, invalid_target])
    selected_target = selected_target.target if selected_target else None

    # Then
    assert selected_target == best_target


def test__target_selector__select_best_with_different_weights():
    # Given
    config = TargetSelectorConfiguration(
        maximum_score_threshold=None, fire_rate_score_threshold=100.0, max_radius=0.5
    )
    rules = [
        (TurretDistanceRule(5, NullTransformProvider()), 0.2),
        (TurretRotationDifferenceRule(NullTransformProvider()), 1),
    ]
    best_target = DummyTrackedTarget(Position(3, 2, 0))
    target2 = DummyTrackedTarget(Position(0.5, 1.5, 0))

    # When
    selected_target = select_target(config, rules, [best_target, target2])
    selected_target = selected_target.target if selected_target else None

    # Then
    assert selected_target == best_target


def test__target_selector__return_none_when_no_target_reach_maximum_score():
    # Given
    config = TargetSelectorConfiguration(
        maximum_score_threshold=80, fire_rate_score_threshold=100.0, max_radius=0.5
    )
    rules = [(TurretDistanceRule(5, NullTransformProvider()), 1)]
    target1 = DummyTrackedTarget(Position(4, 2, 0))
    target2 = DummyTrackedTarget(Position(3, 0, 3))
    target3 = DummyTrackedTarget(Position(4.5, 0, 0))

    # When
    selected_target = select_target(config, rules, [target1, target2, target3])

    # Given
    assert selected_target is None
