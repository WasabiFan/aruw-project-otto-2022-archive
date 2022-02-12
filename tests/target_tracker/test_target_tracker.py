from typing import List, Set

import numpy as np

from project_otto.configuration.deserialization import load_yaml_from_file
from project_otto.frames import WorldFrame
from project_otto.robomaster import TeamColor
from project_otto.spatial import Position
from project_otto.target_detector import DetectedTargetPosition, WorldDetectedTargetSet
from project_otto.target_tracker import (
    TargetConfiguration,
    TargetTracker,
    TrackedTarget,
    TrackerConfiguration,
)
from project_otto.timestamps import JetsonTimestamp, OdometryTimestamp


class DummyTrackedTarget(TrackedTarget):
    """Dummy tracked target which simply accepts a new position and stores its age."""

    def __init__(
        self,
        config: TargetConfiguration,
        initial_position: Position[WorldFrame],
        initial_timestamp: JetsonTimestamp,
    ):
        super().__init__(config, initial_position, initial_timestamp)
        self.position_history = [initial_position]
        self.time = initial_timestamp
        self._last_measured_timestamp = initial_timestamp

    @property
    def latest_estimated_position(self) -> Position[WorldFrame]:
        return self.position_history[-1]

    @property
    def last_measured_timestamp(self) -> JetsonTimestamp:
        return self._last_measured_timestamp

    def set_last_measured_timestamp(self, timestamp: JetsonTimestamp):
        self._last_measured_timestamp = timestamp

    def update_from_new_position_measurement(
        self, position: Position[WorldFrame], timestamp: JetsonTimestamp
    ):
        self.position_history.append(position)
        self.time = timestamp
        self._last_measured_timestamp = timestamp

    def update_from_extrapolation(self, timestamp: JetsonTimestamp):
        self.time = timestamp

    def __eq__(self, other: "DummyTrackedTarget"):
        if self.position_history == other.position_history and self.time == other.time:
            return True
        return False


test_tracker_config = TrackerConfiguration(max_distance=8.0, max_staleness=32)
test_target_config = TargetConfiguration(
    num_independent_vars=3,
    num_derivatives=2,
    num_measured_vars=3,
    ode_coefficients=np.array(
        [[[0, 0, 0], [0, 0, 0]], [[0, 0, 0], [0, 0, 0]], [[0, 0, 0], [0, 0, 0]]]
    ),
    intrinsic_noise=np.array([[0, 0, 0], [0, 0, 0], [1, 1, 1]]),
    measurement_map=np.array(
        [
            [[1, 0, 0], [0, 0, 0], [0, 0, 0]],
            [[0, 1, 0], [0, 0, 0], [0, 0, 0]],
            [[0, 0, 1], [0, 0, 0], [0, 0, 0]],
        ]
    ),
    measurement_covariance=np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]]),
)


def create_dummy_tracked_target(
    position_history: List[Position[WorldFrame]], latest_timestamp: JetsonTimestamp
):
    target = DummyTrackedTarget(test_target_config, position_history[0], latest_timestamp)
    target.position_history = position_history
    return target


def test__deserialization__successful_deserialization():
    # When
    deserialized_config = load_yaml_from_file(
        "tests/target_tracker/test_config.yaml", TrackerConfiguration
    )

    # Then
    assert deserialized_config == test_tracker_config


def test__update__no_measured_targets_yields_no_tracked_targets():
    target_tracker = TargetTracker(test_tracker_config, test_target_config, DummyTrackedTarget)
    measured_targets = WorldDetectedTargetSet(set(), JetsonTimestamp(0), OdometryTimestamp(0))

    # When
    target_tracker.update(measured_targets)

    # Then
    assert target_tracker.all_tracked_targets == []


def test__update__creates_new_measured_target():
    # Given
    target_tracker = TargetTracker(test_tracker_config, test_target_config, DummyTrackedTarget)
    detected_target = DetectedTargetPosition(TeamColor.BLUE, Position(0, 0, 0, WorldFrame))
    measured_targets = WorldDetectedTargetSet(
        {detected_target}, JetsonTimestamp(0), OdometryTimestamp(0)
    )
    expected_target_list = [
        create_dummy_tracked_target([Position(0, 0, 0, WorldFrame)], JetsonTimestamp(0))
    ]

    # When
    target_tracker.update(measured_targets)

    # Then
    assert target_tracker.all_tracked_targets == expected_target_list


def test__update__one_measured_target_correlates_when_sufficiently_close():
    # Given
    target_tracker = TargetTracker(test_tracker_config, test_target_config, DummyTrackedTarget)
    target_tracker._targets = [  # type: ignore[reportPrivateUsage]
        DummyTrackedTarget(test_target_config, Position(0, 0, 0), JetsonTimestamp(0))
    ]
    detected_target_set = {DetectedTargetPosition(TeamColor.BLUE, Position(1, 1, 1, WorldFrame))}
    measured_targets = WorldDetectedTargetSet(
        detected_target_set, JetsonTimestamp(1), OdometryTimestamp(1)
    )
    expected_target_list = [create_dummy_tracked_target([Position(0, 0, 0)], JetsonTimestamp(1))]
    expected_target_list[0].position_history.append(Position(1, 1, 1, WorldFrame))

    # When
    target_tracker.update(measured_targets)

    # Then
    assert target_tracker.all_tracked_targets == expected_target_list


def test__update__creates_new_target_when_measured_too_far():
    # Given
    target_tracker = TargetTracker(test_tracker_config, test_target_config, DummyTrackedTarget)
    target_tracker._targets = [  # type: ignore[reportPrivateUsage]
        DummyTrackedTarget(test_target_config, Position(0, 0, 0), JetsonTimestamp(0))
    ]
    detected_target_set = {
        DetectedTargetPosition(
            TeamColor.BLUE, Position(test_tracker_config.max_distance + 1, 0, 0, WorldFrame)
        )
    }
    measured_targets = WorldDetectedTargetSet(
        detected_target_set, JetsonTimestamp(1), OdometryTimestamp(1)
    )
    expected_target_list = [
        create_dummy_tracked_target([Position(0, 0, 0, WorldFrame)], JetsonTimestamp(1)),
        create_dummy_tracked_target(
            [Position(test_tracker_config.max_distance + 1, 0, 0, WorldFrame)], JetsonTimestamp(1)
        ),
    ]

    # When
    target_tracker.update(measured_targets)

    # Then
    assert target_tracker.all_tracked_targets == expected_target_list


def test__update__closer_measurement_gets_correlated():
    # Given
    target_tracker = TargetTracker(test_tracker_config, test_target_config, DummyTrackedTarget)
    target_tracker._targets = [  # type: ignore[reportPrivateUsage]
        DummyTrackedTarget(test_target_config, Position(0, 0, 0), JetsonTimestamp(0))
    ]
    detected_target_set = {
        DetectedTargetPosition(TeamColor.BLUE, Position(1, 0, 0, WorldFrame)),
        DetectedTargetPosition(TeamColor.BLUE, Position(1, 1, 1, WorldFrame)),
    }
    measured_targets = WorldDetectedTargetSet(
        detected_target_set, JetsonTimestamp(1), OdometryTimestamp(1)
    )
    expected_target_list = [
        create_dummy_tracked_target([Position(0, 0, 0), Position(1, 0, 0)], JetsonTimestamp(1)),
        create_dummy_tracked_target([Position(1, 1, 1)], JetsonTimestamp(1)),
    ]

    # When
    target_tracker.update(measured_targets)

    # Then
    assert target_tracker.all_tracked_targets == expected_target_list


def test__update__drops_stale_target():
    # Given
    target_tracker = TargetTracker(test_tracker_config, test_target_config, DummyTrackedTarget)
    target_tracker._targets = [  # type: ignore[reportPrivateUsage]
        DummyTrackedTarget(test_target_config, Position(0, 0, 0), JetsonTimestamp(0))
    ]
    detected_target_set: Set[DetectedTargetPosition[WorldFrame]] = set()
    measured_targets = WorldDetectedTargetSet(
        detected_target_set,
        JetsonTimestamp(test_tracker_config.max_staleness + 1),
        OdometryTimestamp(1),
    )

    # When
    target_tracker.update(measured_targets)

    # Then
    assert target_tracker.all_tracked_targets == []
