from typing import Any, List, Set

import numpy as np

from project_otto.config_deserialization import load_yaml_from_file
from project_otto.frames import WorldFrame
from project_otto.robomaster import TeamColor
from project_otto.spatial import LinearUncertainty, MeasuredPosition, Position
from project_otto.target_detector import DetectedTargetPosition, WorldDetectedTargetSet
from project_otto.target_tracker import (
    TargetConfiguration,
    TargetTracker,
    TrackedTarget,
    TrackerConfiguration,
)
from project_otto.time import Duration
from project_otto.timestamps import JetsonTimestamp, OdometryTimestamp


class DummyTrackedTarget(TrackedTarget):
    """Dummy tracked target which simply accepts a new position and stores its age."""

    def __init__(
        self,
        config: TargetConfiguration,
        initial_measurement: MeasuredPosition[WorldFrame],
        initial_timestamp: JetsonTimestamp,
        instance_id: int,
    ):
        super().__init__(initial_timestamp, instance_id)
        self.position_history = [initial_measurement.position]
        self.time = initial_timestamp

    @property
    def latest_estimated_position(self) -> Position[WorldFrame]:
        return self.position_history[-1]

    def extrapolate_position(self, timestamp: JetsonTimestamp) -> Position[WorldFrame]:
        return self.position_history[-1]

    def update_from_new_position_measurement(
        self, measurement: MeasuredPosition[WorldFrame], timestamp: JetsonTimestamp
    ):
        self.position_history.append(measurement.position)
        self.time = timestamp

    def update_from_extrapolation(self, timestamp: JetsonTimestamp):
        self.time = timestamp

    def __eq__(self, other: Any):
        if self.position_history == other.position_history and self.time == other.time:
            return True
        return False


test_tracker_config = TrackerConfiguration(max_distance=8.0, max_staleness=Duration(32))
test_target_config = TargetConfiguration(
    num_independent_vars=3,
    num_derivatives=2,
    num_measured_vars=3,
    initial_derivative_variance=[1e13] * 6,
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
)


def create_expected_target(
    position_history: List[Position[WorldFrame]],
    latest_timestamp: JetsonTimestamp,
    instance_id: int,
):
    target = DummyTrackedTarget(
        test_target_config,
        MeasuredPosition(
            position_history[0], LinearUncertainty[WorldFrame].from_variances(1, 1, 1)
        ),
        latest_timestamp,
        instance_id,
    )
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
    detected_target = DetectedTargetPosition(
        1.0,
        TeamColor.BLUE,
        MeasuredPosition(
            Position[WorldFrame](0, 0, 0), LinearUncertainty[WorldFrame].from_variances(1, 1, 1)
        ),
    )
    measured_targets = WorldDetectedTargetSet(
        {detected_target}, JetsonTimestamp(0), OdometryTimestamp(0)
    )
    expected_target_list = [
        create_expected_target([Position[WorldFrame](0, 0, 0)], JetsonTimestamp(0), 1)
    ]

    # When
    target_tracker.update(measured_targets)

    # Then
    assert target_tracker.all_tracked_targets == expected_target_list


def test__update__one_measured_target_correlates_when_sufficiently_close():
    # Given
    target_tracker = TargetTracker(test_tracker_config, test_target_config, DummyTrackedTarget)
    target_tracker._targets = [  # pyright: ignore[reportPrivateUsage]
        DummyTrackedTarget(
            test_target_config,
            MeasuredPosition(
                Position(0, 0, 0), LinearUncertainty[WorldFrame].from_variances(1, 1, 1)
            ),
            JetsonTimestamp(0),
            1,
        )
    ]
    detected_target_set = {
        DetectedTargetPosition(
            1.0,
            TeamColor.BLUE,
            MeasuredPosition(
                Position[WorldFrame](1, 1, 1), LinearUncertainty[WorldFrame].from_variances(1, 1, 1)
            ),
        )
    }
    measured_targets = WorldDetectedTargetSet(
        detected_target_set, JetsonTimestamp(1), OdometryTimestamp(1)
    )
    expected_target_list = [create_expected_target([Position(0, 0, 0)], JetsonTimestamp(1), 1)]
    expected_target_list[0].position_history.append(Position[WorldFrame](1, 1, 1))

    # When
    target_tracker.update(measured_targets)

    # Then
    assert target_tracker.all_tracked_targets == expected_target_list


def test__update__creates_new_target_when_measured_too_far():
    # Given
    target_tracker = TargetTracker(test_tracker_config, test_target_config, DummyTrackedTarget)
    target_tracker._targets = [  # pyright: ignore[reportPrivateUsage]
        DummyTrackedTarget(
            test_target_config,
            MeasuredPosition(
                Position(0, 0, 0), LinearUncertainty[WorldFrame].from_variances(1, 1, 1)
            ),
            JetsonTimestamp(0),
            1,
        )
    ]
    detected_target_set = {
        DetectedTargetPosition(
            1.0,
            TeamColor.BLUE,
            MeasuredPosition(
                Position[WorldFrame](test_tracker_config.max_distance + 1, 0, 0),
                LinearUncertainty[WorldFrame].from_variances(1, 1, 1),
            ),
        )
    }
    measured_targets = WorldDetectedTargetSet(
        detected_target_set, JetsonTimestamp(1), OdometryTimestamp(1)
    )
    expected_target_list = [
        create_expected_target([Position[WorldFrame](0, 0, 0)], JetsonTimestamp(1), 1),
        create_expected_target(
            [Position[WorldFrame](test_tracker_config.max_distance + 1, 0, 0)],
            JetsonTimestamp(1),
            2,
        ),
    ]

    # When
    target_tracker.update(measured_targets)

    # Then
    assert target_tracker.all_tracked_targets == expected_target_list


def test__update__closer_measurement_gets_correlated():
    # Given
    target_tracker = TargetTracker(test_tracker_config, test_target_config, DummyTrackedTarget)
    target_tracker._targets = [  # pyright: ignore[reportPrivateUsage]
        DummyTrackedTarget(
            test_target_config,
            MeasuredPosition(
                Position(0, 0, 0), LinearUncertainty[WorldFrame].from_variances(1, 1, 1)
            ),
            JetsonTimestamp(0),
            1,
        )
    ]
    detected_target_set = {
        DetectedTargetPosition(
            1.0,
            TeamColor.BLUE,
            MeasuredPosition(
                Position[WorldFrame](1, 0, 0), LinearUncertainty[WorldFrame].from_variances(1, 1, 1)
            ),
        ),
        DetectedTargetPosition(
            1.0,
            TeamColor.BLUE,
            MeasuredPosition(
                Position[WorldFrame](1, 1, 1), LinearUncertainty[WorldFrame].from_variances(1, 1, 1)
            ),
        ),
    }
    measured_targets = WorldDetectedTargetSet(
        detected_target_set, JetsonTimestamp(1), OdometryTimestamp(1)
    )
    expected_target_list = [
        create_expected_target([Position(0, 0, 0), Position(1, 0, 0)], JetsonTimestamp(1), 1),
        create_expected_target([Position(1, 1, 1)], JetsonTimestamp(1), 2),
    ]

    # When
    target_tracker.update(measured_targets)

    # Then
    assert target_tracker.all_tracked_targets == expected_target_list


def test__update__drops_stale_target():
    # Given
    target_tracker = TargetTracker(test_tracker_config, test_target_config, DummyTrackedTarget)
    target_tracker._targets = [  # pyright: ignore[reportPrivateUsage]
        DummyTrackedTarget(
            test_target_config,
            MeasuredPosition(
                Position(0, 0, 0), LinearUncertainty[WorldFrame].from_variances(1, 1, 1)
            ),
            JetsonTimestamp(0),
            1,
        )
    ]
    detected_target_set: Set[DetectedTargetPosition[WorldFrame]] = set()
    measured_targets = WorldDetectedTargetSet(
        detected_target_set,
        JetsonTimestamp(test_tracker_config.max_staleness.duration_microsecs + 1),
        OdometryTimestamp(1),
    )

    # When
    target_tracker.update(measured_targets)

    # Then
    assert target_tracker.all_tracked_targets == []
