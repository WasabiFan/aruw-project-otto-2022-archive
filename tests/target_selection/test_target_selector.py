from project_otto.frames import WorldFrame
from project_otto.spatial import Position
from project_otto.target_selection import (
    TargetSelector,
    TargetSelectorConfig,
    TurretDistanceRule,
    TurretRotationDifferenceRule,
)
from project_otto.target_tracker import TrackedTarget
from project_otto.timestamps import JetsonTimestamp


class DummyTrackedTarget(TrackedTarget):
    """
    Stub class for TrackedTarget that takes a position, velocity, acceleration and returns them.
    """

    _position: Position[WorldFrame]

    def __init__(self, initial_position: Position[WorldFrame], initial_timestamp: JetsonTimestamp):
        """
        Constructor.

        Args:
            position: a spatial Position of a certain frame
            frametimestamp: a frametimestamp(may change)
        """
        self._position = initial_position

    @property
    def latest_estimated_position(self) -> Position[WorldFrame]:
        """
        Property getter.

        Returns:
            The current position from the most recent udpate.
        """
        return self._position


def test__target_selector__return_none_when_no_valid_target():
    # Given
    config = TargetSelectorConfig([(TurretDistanceRule(5), 1)], maximum_score_threshold=None)
    target_selector = TargetSelector(config)
    invalid_target1 = DummyTrackedTarget(Position(10, 0, 0), JetsonTimestamp(0))
    invalid_target2 = DummyTrackedTarget(Position(0, 0, 10), JetsonTimestamp(0))

    # When
    selected_target = target_selector.select_target([invalid_target1, invalid_target2])

    # Then
    assert selected_target is None


def test__target_selector__select_best_target():
    # Given
    config = TargetSelectorConfig(
        [(TurretDistanceRule(5), 1), (TurretRotationDifferenceRule(), 1)],
        maximum_score_threshold=None,
    )
    target_selector = TargetSelector(config)
    best_target = DummyTrackedTarget(Position(2, 1, 0), JetsonTimestamp(0))
    target2 = DummyTrackedTarget(Position(1, 2, 0), JetsonTimestamp(0))
    invalid_target = DummyTrackedTarget(Position(5.1, 0, 0), JetsonTimestamp(0))

    # When
    selected_target = target_selector.select_target([best_target, target2, invalid_target])

    # Then
    assert selected_target == best_target


def test__target_selector__select_best_with_different_weights():
    # Given
    config = TargetSelectorConfig(
        [(TurretDistanceRule(5), 0.2), (TurretRotationDifferenceRule(), 1)],
        maximum_score_threshold=None,
    )
    target_selector = TargetSelector(config)
    best_target = DummyTrackedTarget(Position(3, 2, 0), JetsonTimestamp(0))
    target2 = DummyTrackedTarget(Position(0.5, 1.5, 0), JetsonTimestamp(0))

    # When
    selected_target = target_selector.select_target([best_target, target2])

    # Then
    assert selected_target == best_target


def test__target_selector__return_none_when_no_target_reach_maximum_score():
    # Given
    config = TargetSelectorConfig([(TurretDistanceRule(5), 1)], maximum_score_threshold=80)
    target_selector = TargetSelector(config)
    target1 = DummyTrackedTarget(Position(4, 2, 0), JetsonTimestamp(0))
    target2 = DummyTrackedTarget(Position(3, 0, 3), JetsonTimestamp(0))
    target3 = DummyTrackedTarget(Position(4.5, 0, 0), JetsonTimestamp(0))

    # When
    selected_target = target_selector.select_target([target1, target2, target3])

    # Given
    assert selected_target is None
