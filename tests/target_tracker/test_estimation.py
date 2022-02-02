import numpy as np
import numpy.typing as npt
import pytest

from project_otto.target_tracker.estimators import (
    Estimation,
    InvalidCovarianceAsymmetricError,
    InvalidCovarianceDiagonalError,
)

Tensor = npt.NDArray[np.float64]


def test__init__valid_pair_accepted():
    # Given
    expectation: Tensor = np.array([0])
    covariance: Tensor = np.array([[0]])

    # When
    estimation = Estimation(expectation, covariance)

    # Then
    assert estimation.expectation == expectation
    assert estimation.covariance == covariance


def test__init__mismatching_covariance_expectation_pair_raises_error():
    # Given
    expectation: Tensor = np.array([0])
    covariance: Tensor = np.array([0])

    # When
    with pytest.raises(ValueError) as exc_info:
        _ = Estimation(expectation, covariance)

    # Then
    assert str(exc_info.value) == "Expected covariance of shape (1, 1), got (1,)."


def test__init__asymmetric_covariance_raises_error():
    # Given
    expectation: Tensor = np.array([0, 0])
    covariance: Tensor = np.array([[0, 1], [0, 0]])

    # When
    with pytest.raises(InvalidCovarianceAsymmetricError) as exc_info:
        _ = Estimation(expectation, covariance)

    # Then
    assert str(exc_info.value) == "Expected tensor covariance to be symmetric."


def test__init__non_positive_definite_covariance_raises_error():
    # Given
    expectation: Tensor = np.array([0])
    covariance: Tensor = np.array([[-1]])

    # When
    with pytest.raises(InvalidCovarianceDiagonalError) as exc_info:
        _ = Estimation(expectation, covariance)

    # Then
    assert str(exc_info.value) == "Expected tensor covariance to be positive semi-definite."
