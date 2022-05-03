import numpy as np
import numpy.typing as npt
import pytest

from project_otto.target_tracker.estimators import (
    Estimation,
    InvalidCovariancePosSemiDefiniteError,
    KalmanFilter,
)

Tensor = npt.NDArray[np.float64]


def test__predict__absolute_evolution_certainty_and_id_evolution_yields_unchanged_covariance():

    # Given
    f: Tensor = np.array([[1]])
    h: Tensor = np.array([[1]])
    q: Tensor = np.array([[0]])
    x: Tensor = np.array([0])
    s: Tensor = np.array([[1]])

    k_filter = KalmanFilter((1,), (1,), h)
    init_estimate = Estimation(x, s)

    # When
    next_estimate = k_filter.predict(init_estimate, f, q)

    # Then
    assert np.all(next_estimate.covariance == s)


def test__predict__absolute_evolution_uncertainty_yields_infinite_covariance():

    # Given
    f: Tensor = np.array([[1]])
    h: Tensor = np.array([[1]])
    q: Tensor = np.array([[1e24]])
    x: Tensor = np.array([0])
    s: Tensor = np.array([[1]])

    k_filter = KalmanFilter((1,), (1,), h)
    init_estimate = Estimation(x, s)

    # When
    next_estimate = k_filter.predict(init_estimate, f, q)

    # Then
    assert np.all(next_estimate.covariance >= 1e24)


def test__predict__zero_evolution_yields_zero_state_tensor():

    # Given
    f: Tensor = np.array([[0]])
    h: Tensor = np.array([[1]])
    q: Tensor = np.array([[1]])
    x: Tensor = np.array([np.random.normal(0, 1)])
    s: Tensor = np.array([[1]])

    k_filter = KalmanFilter((1,), (1,), h)
    init_estimate = Estimation(x, s)

    # When
    next_estimate = k_filter.predict(init_estimate, f, q)

    # Then
    assert np.all(next_estimate.expectation == 0)


def test__predict__exact_case():

    # Given
    f: Tensor = np.array([[2, 1], [0, -1]])
    h: Tensor = np.array([[1, 0]])
    q: Tensor = np.array([[1, 0], [0, 1]])
    x0: Tensor = np.array([1, 0])
    x1: Tensor = np.array([0, 1])
    s: Tensor = np.array([[1, 0], [0, 1]])

    k_filter = KalmanFilter((2,), (1,), h)
    init_estimate0 = Estimation(x0, s)
    init_estimate1 = Estimation(x1, s)

    # When
    next_estimate0 = k_filter.predict(init_estimate0, f, q)
    next_estimate1 = k_filter.predict(init_estimate1, f, q)

    # Then
    expected_x0: Tensor = np.array([2, 0])
    expected_x1: Tensor = np.array([1, -1])
    expected_s: Tensor = np.array([[6, -1], [-1, 2]])
    assert np.all(next_estimate0.expectation == expected_x0)
    assert np.all(next_estimate1.expectation == expected_x1)
    assert np.allclose(next_estimate0.covariance, expected_s)


def test__filter__absolute_measurement_certainty_yields_absolute_acceptance_of_measurement():

    # Given
    h: Tensor = np.array([[1]])
    r: Tensor = np.array([[0]])
    x: Tensor = np.array([0])
    s: Tensor = np.array([[1]])
    z: Tensor = np.array([np.random.normal(0, 1)])

    k_filter = KalmanFilter((1,), (1,), h)
    predict_est = Estimation(x, s)

    # When
    filtered_est = k_filter.filter(predict_est, z, r)

    # Then
    assert np.all(filtered_est.expectation == z)
    assert np.all(filtered_est.covariance == 0)


def test__filter__absolute_measurement_uncertainty_yields_absolute_rejection_of_measurement():

    # Given
    h: Tensor = np.array([[1]])
    r: Tensor = np.array([[1e24]])
    x: Tensor = np.array([0])
    s: Tensor = np.array([[1]])
    z: Tensor = np.array([np.random.normal(0, 1)])

    k_filter = KalmanFilter((1,), (1,), h)
    predict_est = Estimation(x, s)

    # When
    filtered_est = k_filter.filter(predict_est, z, r)

    # Then
    assert np.allclose(filtered_est.expectation, predict_est.expectation)
    assert np.allclose(filtered_est.covariance, predict_est.covariance)


def test__filter__equal_measurement_and_prediction_yields_equal_updated_value():

    # Given
    h: Tensor = np.array([[1]])
    r: Tensor = np.array([[1]])
    x: Tensor = np.array([np.random.normal(0, 1)])
    s: Tensor = np.array([[1]])
    z: Tensor = x.copy()

    k_filter = KalmanFilter((1,), (1,), h)
    predict_est = Estimation(x, s)

    # When
    filtered_est = k_filter.filter(predict_est, z, r)

    # Then
    assert np.all(predict_est.expectation == filtered_est.expectation)


def test__filter__exact_case():

    # Given
    h: Tensor = np.array([[1, 0]])
    r: Tensor = np.array([[1]])
    x0: Tensor = np.array([1, 0])
    x1: Tensor = np.array([2, 1])
    s: Tensor = np.array([[1, 0], [0, 1]])
    z0: Tensor = np.array([-1])
    z1: Tensor = np.array([4])

    k_filter = KalmanFilter((2,), (1,), h)
    pred_estimate0 = Estimation(x0, s)
    pred_estimate1 = Estimation(x1, s)

    # When
    next_estimate0 = k_filter.filter(pred_estimate0, z0, r)
    next_estimate1 = k_filter.filter(pred_estimate1, z1, r)

    # Then
    # Kalman gain is [1/2, 0]
    expected_x0: Tensor = np.array([0, 0])
    expected_x1: Tensor = np.array([3, 1])
    expected_s: Tensor = np.array([[0.5, 0], [0, 1]])
    assert np.all(next_estimate0.expectation == expected_x0)
    assert np.all(next_estimate1.expectation == expected_x1)
    assert np.all(next_estimate0.covariance == expected_s)


def test__filter__negative_values_in_measurement_covariance_diagonal_raises_error():
    # Given
    h: Tensor = np.array([[1]])
    r: Tensor = np.array([[-1]])
    filter = KalmanFilter((1,), (1,), h)
    x0: Tensor = np.array([1])
    s: Tensor = np.array([[1]])
    z0: Tensor = np.array([0])

    pred_estimate0 = Estimation(x0, s)

    # When
    with pytest.raises(InvalidCovariancePosSemiDefiniteError) as exc_info:
        _ = filter.filter(pred_estimate0, z0, r)

    # Then
    assert (
        str(exc_info.value)
        == "Expected tensor measurement_covariance to be positive semi-definite."
    )
