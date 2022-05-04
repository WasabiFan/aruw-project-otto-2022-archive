import dataclasses

import numpy as np
import pytest

from project_otto.config_deserialization import load_yaml_from_file
from project_otto.frames import WorldFrame
from project_otto.spatial import LinearUncertainty, MeasuredPosition, Position
from project_otto.target_tracker import OpenCVKalmanTrackedTarget, TargetConfiguration
from project_otto.target_tracker._cv_kalman_tracked_target import (
    _build_initial_covariance,  # pyright: ignore[reportPrivateUsage]
)
from project_otto.timestamps import JetsonTimestamp
from tests._test_utils import approx

test_config = TargetConfiguration(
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


def test__deserialization__successful_deserialization():
    # Given
    expected_config = test_config

    # When
    deserialized_config = load_yaml_from_file(
        "tests/target_tracker/test_config.yaml", TargetConfiguration
    )

    # Then
    # For getting around the numpy array comparisons
    for field in deserialized_config.__dict__:
        assert np.all(deserialized_config.__dict__[field] == expected_config.__dict__[field])


def test__init__approximately_accepts_init_position():
    # Given
    init_pos = Position[WorldFrame](1, 1, 1)
    init_measurement = MeasuredPosition(
        init_pos, LinearUncertainty[WorldFrame].from_variances(1, 1, 1)
    )
    init_time = JetsonTimestamp(1000000)

    # When
    tracked_target = OpenCVKalmanTrackedTarget(test_config, init_measurement, init_time, 1)

    # Then
    assert tracked_target.latest_update_timestamp == init_time
    assert tracked_target.instance_id == 1
    assert tracked_target.latest_estimated_position.as_tuple() == approx((1, 1, 1))


def test__init__correct_requested_initial_uncertainties():
    # Given
    config = TargetConfiguration(**dataclasses.asdict(test_config))
    config.initial_derivative_variance = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]

    # When
    initial_covariance = _build_initial_covariance(config)

    # Then
    assert initial_covariance == approx(np.diag([1e12, 1e12, 1e12, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0]))


def test__init__raises_exception_for_malformed_derivative_covariance():
    # Given
    config = TargetConfiguration(**dataclasses.asdict(test_config))
    config.initial_derivative_variance = [1.0, 2.0, 3.0]  # missing three entries

    init_pos = Position[WorldFrame](1, 1, 1)
    init_measurement = MeasuredPosition(
        init_pos, LinearUncertainty[WorldFrame].from_variances(1, 1, 1)
    )
    init_time = JetsonTimestamp(1000000)

    # When
    with pytest.raises(ValueError) as e:
        _ = OpenCVKalmanTrackedTarget(config, init_measurement, init_time, 1)

    # Then
    assert str(e.value) == "initial_derivative_variance expected to be length 6, got 3"


def test__extrapolate_position__first_extrapolation_yields_no_movement():
    # Given
    init_pos = Position[WorldFrame](0, 0, 0)
    init_measurement = MeasuredPosition(
        init_pos, LinearUncertainty[WorldFrame].from_variances(1, 1, 1)
    )
    init_time = JetsonTimestamp(0)
    tracked_target = OpenCVKalmanTrackedTarget(test_config, init_measurement, init_time, 1)
    final_time = JetsonTimestamp(1000000)

    # When
    extrapolated_pos = tracked_target.extrapolate_position(final_time)

    # Then
    assert extrapolated_pos == Position[WorldFrame](0, 0, 0)


def test__extrapolate_position__preserves_internal_state():
    # Given
    init_pos = Position[WorldFrame](0, 0, 0)
    init_measurement = MeasuredPosition(
        init_pos, LinearUncertainty[WorldFrame].from_variances(1, 1, 1)
    )
    init_time = JetsonTimestamp(0)
    tracked_target = OpenCVKalmanTrackedTarget(test_config, init_measurement, init_time, 1)
    init_attributes = tracked_target.__dict__
    final_time = JetsonTimestamp(1000000)

    # When
    _ = tracked_target.extrapolate_position(final_time)

    # Then
    assert tracked_target.__dict__ == init_attributes


def test__update_from_new_position_measurement__first_update_deduces_and_accepts_velocity():
    # Given
    init_pos = Position[WorldFrame](0, 0, 0)
    init_measurement = MeasuredPosition(
        init_pos, LinearUncertainty[WorldFrame].from_variances(1, 1, 1)
    )
    init_time = JetsonTimestamp(0)
    tracked_target = OpenCVKalmanTrackedTarget(test_config, init_measurement, init_time, 1)
    new_pos = Position[WorldFrame](1, 0, 0)
    new_measurement = MeasuredPosition(
        new_pos, LinearUncertainty[WorldFrame].from_variances(1, 1, 1)
    )
    new_time = JetsonTimestamp(1000000)

    # When
    tracked_target.update_from_new_position_measurement(new_measurement, new_time)

    # Then
    assert tracked_target.latest_estimated_position.as_tuple() == approx((1, 0, 0))
    assert tracked_target.latest_estimated_velocity.as_tuple() == approx((1, 0, 0))


def test__update_from_extrapolation__updated_position_equals_extrapolation():
    # Given
    init_pos = Position[WorldFrame](0, 0, 0)
    init_measurement = MeasuredPosition(
        init_pos, LinearUncertainty[WorldFrame].from_variances(1, 1, 1)
    )
    init_time = JetsonTimestamp(0)
    tracked_target = OpenCVKalmanTrackedTarget(test_config, init_measurement, init_time, 1)
    final_time = JetsonTimestamp(1000000)
    extrapolated_pos = tracked_target.extrapolate_position(final_time)

    # When
    tracked_target.update_from_extrapolation(final_time)

    # Then
    assert tracked_target.latest_estimated_position == extrapolated_pos
