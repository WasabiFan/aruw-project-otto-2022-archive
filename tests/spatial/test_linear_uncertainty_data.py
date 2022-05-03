import numpy as np
import numpy.typing as npt
import pytest

from project_otto.spatial import Frame, LinearUncertainty


class F(Frame):
    """Frame for testing."""

    pass


def test__from_variances__constructs_diagonal_matrix():
    # Given
    x = 5
    y = 6
    z = 7

    # When
    uncertainty = LinearUncertainty[F].from_variances(x, y, z)

    # Then
    assert np.array_equal(uncertainty.covariance, np.array([[5, 0, 0], [0, 6, 0], [0, 0, 7]]))


def test__constructor__errors_on_improper_size():
    # Given
    matrix: npt.NDArray[np.float64] = np.zeros((4, 3), dtype=np.float64)

    # When
    with pytest.raises(ValueError) as e:
        _ = LinearUncertainty[F](matrix)

    # Then
    assert str(e.value) == "LinearUncertainty requires 3x3 covariance matrix, got 4x3"
