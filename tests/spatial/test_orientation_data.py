from typing import Any

import numpy as np
import pytest
from numpy.testing import assert_array_almost_equal

from project_otto.spatial import Frame, Orientation


class F(Frame):
    """Frame for testing."""

    pass


def test__init__produces_correct_components_for_already_normed_quaternions():
    # Given
    orientation_0 = Orientation(1, 0, 0, 0, F)
    orientation_1 = Orientation(0.8944272, 0, 0.4472136, 0, F)

    # Then
    assert (
        orientation_0.w == 1
        and orientation_0.x == 0
        and orientation_0.y == 0
        and orientation_0.z == 0
    )
    assert (
        orientation_1.w == pytest.approx(0.8944272)
        and orientation_1.x == 0
        and orientation_1.y == pytest.approx(0.4472136)
        and orientation_1.z == 0
    )


def test__init__normalizes_non_normed_quaternion():
    # Given
    orientation = Orientation(2, 0, 1, 0, F)

    # When
    normed = orientation.as_tuple()

    # Then
    assert_array_almost_equal(normed, (0.8944272, 0, 0.4472136, 0))


def test__init__retains_normed_quaternion():
    # Given
    orientation = Orientation(0.8944272, 0, 0.4472136, 0, F)

    # When
    normed = orientation.as_tuple()

    # Then
    assert_array_almost_equal(normed, (0.8944272, 0, 0.4472136, 0))


def test__eq__equivalent_orientations_are_equal():
    # Given
    orientation_0 = Orientation(4.0, 3.0, 2.0, 1.0, F)
    orientation_1 = Orientation(4, 3, 2, 1, F)
    orientation_2 = Orientation(1, 2, 3, 4, F)

    # Then
    assert orientation_0 == orientation_0
    assert orientation_1 == orientation_1
    assert orientation_2 == orientation_2
    assert orientation_0 == orientation_1
    assert orientation_1 == orientation_0


def test__eq__distinct_orientations_are_not_equal():
    # Given
    orientation_0 = Orientation(4.0, 3.0, 2.0, 1.0, F)
    orientation_1 = Orientation(4, 3, 2, 1, F)
    orientation_2 = Orientation(1, 2, 3, 4, F)

    # Then
    assert orientation_0 != orientation_2
    assert orientation_2 != orientation_0
    assert orientation_1 != orientation_2
    assert orientation_2 != orientation_1


def test__repr__orientation_describes_four_named_components():
    # Given
    orientation = Orientation(1, 0, 0, 0, F)

    # Then
    assert orientation.__repr__() == "Orientation(w=1.0, x=0.0, y=0.0, z=0.0)"


def test__str__orientation_describes_four_named_components():
    # Given
    orientation = Orientation(1, 0, 0, 0, F)

    # Then
    assert orientation.__str__() == "Orientation(w=1.0, x=0.0, y=0.0, z=0.0)"


def test__as_tuple__returns_xyz_tuple():
    # Given
    orientation = Orientation(4.0, 3.0, 2.0, 1.0, F)

    # Then
    assert orientation.as_tuple() == (orientation.w, orientation.x, orientation.y, orientation.z)


def test__from_values__constructs_equivalent_orientation_from_list():
    # Given
    values = [4.0, 3.0, 2.0, 1.0]

    # When
    orientation = Orientation.from_values(values, F)

    # Then
    assert orientation == Orientation(4.0, 3.0, 2.0, 1.0)


def test__from_values__constructs_equivalent_orientation_from_np_array():
    # Given
    values: np.ndarray[Any, Any] = np.array([4.0, 3.0, 2.0, 1.0])

    # When
    orientation = Orientation.from_values(values, F)

    # Then
    assert orientation == Orientation(4.0, 3.0, 2.0, 1.0)


def test__from_values__raises_error_on_improper_length():
    # Given
    values = [4.0, 3.0, 2.0]

    # When
    with pytest.raises(ValueError) as exception:
        _ = Orientation.from_values(values, F)

    # Then
    assert (
        str(exception.value)
        == "expected quaternion as a four-tuple (w, x, y, z), got object with length 3"
    )


def test__conjugate__returns_reverse_rotation():
    # Given
    # Rotation positive 90 degrees about the X axis
    orientation = Orientation(0.525322, 0.8509035, 0, 0, F)

    #  When
    conjugate = orientation.conjugate(Any)

    # Then
    # Rotation negative 90 degrees about the X axis
    assert_array_almost_equal(conjugate.as_tuple(), (0.525322, -0.8509035, 0, 0))
