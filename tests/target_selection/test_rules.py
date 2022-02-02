from pytest import approx

from project_otto.frames import WorldFrame
from project_otto.spatial import Position
from project_otto.target_selection import TurretDistanceRule, TurretRotationDifferenceRule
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


def test__rotation_rule__correct_score():
    # Given
    position_0 = Position(8, 6, 11, WorldFrame)
    target_0 = DummyTrackedTarget(position_0, JetsonTimestamp(0))
    position_1 = Position(-1, 0, 0, WorldFrame)
    target_1 = DummyTrackedTarget(position_1, JetsonTimestamp(0))

    # When
    rotation_rule = TurretRotationDifferenceRule()
    target_0_rotation_score = rotation_rule.get_score(target_0)
    target_1_rotation_score = rotation_rule.get_score(target_1)

    # Then
    assert target_0_rotation_score == approx(31.912, abs=1e-3) and target_1_rotation_score == 100


def test__distance_rule__correct_score():
    # Given
    position_0 = Position(4, 6, 4, WorldFrame)
    target_0 = DummyTrackedTarget(position_0, JetsonTimestamp(0))

    position_1 = Position(1.0, 2.0, 3.0, WorldFrame)
    target_1 = DummyTrackedTarget(position_1, JetsonTimestamp(0))

    # When
    distance_rule = TurretDistanceRule(5)
    target_0_distance_score = distance_rule.get_score(target_0)
    target_1_distance_score = distance_rule.get_score(target_1)

    # Then
    assert target_0_distance_score is None and target_1_distance_score == approx(74.833, abs=1e-3)


def test__distance_and_rotation_rule__easy_targets_have_lower_score():
    # Given
    position_0 = Position(1, 2, 1, WorldFrame)
    target_0 = DummyTrackedTarget(position_0, JetsonTimestamp(0))

    # When
    position_1 = Position(-5, 0, 0, WorldFrame)
    target_1 = DummyTrackedTarget(position_1, JetsonTimestamp(0))
    distance_rule = TurretDistanceRule(5)
    rotation_rule = TurretRotationDifferenceRule()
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
    target_0 = DummyTrackedTarget(position_0, JetsonTimestamp(0))

    # When
    distance_rule = TurretDistanceRule(5)
    target_0_distance_score = distance_rule.get_score(target_0)

    # Then
    assert target_0_distance_score is None
