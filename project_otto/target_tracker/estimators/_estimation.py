from dataclasses import dataclass

import numpy as np
import numpy.typing as npt

Tensor = npt.NDArray[np.float64]


def assert_valid_covariance(tensor_name: str, tensor: Tensor):
    """Shortcut for covariance property checking."""
    flattened_tensor: Tensor = np.reshape(tensor, 2 * (int(np.sqrt(np.prod(tensor.shape))),))
    if np.any(np.diag(flattened_tensor) < 0):
        raise InvalidCovarianceDiagonalError(tensor_name)
    if not np.allclose(flattened_tensor, np.transpose(flattened_tensor)):
        raise InvalidCovarianceAsymmetricError(tensor_name)


@dataclass
class Estimation:
    """
    Normally distributed estimation of a system of variables.
    """

    expectation: Tensor
    covariance: Tensor

    def __post_init__(self):
        """
        Validates state-covariance pair.
        """
        if self.covariance.shape != 2 * self.expectation.shape:
            raise ValueError(
                f"Expected covariance of shape {2 * self.expectation.shape}, got "
                + f"{self.covariance.shape}."
            )
        assert_valid_covariance("covariance", self.covariance)

    def as_tuple(self):
        """
        Returns self as a tuple of state and covariance.
        """
        return self.expectation, self.covariance


class InvalidCovarianceDiagonalError(Exception):
    """Exception raised when given array for covariance has negative entries in diagonal."""

    def __init__(self, tensor_name: str):
        super().__init__(f"Expected tensor {tensor_name} to be positive semi-definite.")


class InvalidCovarianceAsymmetricError(Exception):
    """Exception raised when given array for covariance is asymmetric."""

    def __init__(self, tensor_name: str):
        super().__init__(f"Expected tensor {tensor_name} to be symmetric.")
