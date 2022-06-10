from typing import Any

import numpy as np
import pytest

from project_otto.spatial import Frame, Vector


class F(Frame):
    """Frame for testing."""

    pass


def test__init__produces_correct_components():
    # Given
    vector_0 = Vector[F](8, 6, 11)
    vector_1 = Vector[F](3.0, 4.0, 5.0)

    # Then
    assert vector_0.x == 8 and vector_0.y == 6 and vector_0.z == 11
    assert vector_1.x == 3.0 and vector_1.y == 4.0 and vector_1.z == 5.0


def test__eq__equivalent_vectors_are_equal():
    # Given
    vector_0 = Vector[F](4.0, 3.0, 2.0)
    vector_1 = Vector[F](4, 3, 2)
    vector_2 = Vector[F](1, 2, 3)

    # Then
    assert vector_0 == vector_0
    assert vector_1 == vector_1
    assert vector_2 == vector_2
    assert vector_0 == vector_1
    assert vector_1 == vector_0
    assert vector_0 != vector_2
    assert vector_2 != vector_0
    assert vector_1 != vector_2
    assert vector_2 != vector_1


def test__eq__distinct_vectors_are_not_equal():
    # Given
    vector_0 = Vector[F](4.0, 3.0, 2.0)
    vector_1 = Vector[F](4, 3, 2)
    vector_2 = Vector[F](1, 2, 3)

    # Then
    assert vector_0 != vector_2
    assert vector_2 != vector_0
    assert vector_1 != vector_2
    assert vector_2 != vector_1


def test__repr__vector_describes_three_named_components():
    # Given
    vector = Vector[F](8, 6, 11)

    # Then
    assert vector.__repr__() == "Vector(x=8.0, y=6.0, z=11.0)"


def test__str__vector_describes_three_named_components():
    # Given
    vector = Vector[F](3, 4, 5)

    # Then
    assert vector.__str__() == "Vector(x=3.0, y=4.0, z=5.0)"


def test__as_tuple__returns_xyz_tuple():
    # Given
    vector = Vector[F](4.0, 3.0, 2.0)

    # Then
    assert vector.as_tuple() == (4.0, 3.0, 2.0)


def test__from_values__constructs_equivalent_vector_from_list():
    # Given
    values = [4.0, 3.0, 2.0]

    # When
    vector = Vector.from_values(values, F)

    # Then
    assert vector == Vector(4.0, 3.0, 2.0)


def test__from_values__constructs_equivalent_vector_from_np_array():
    # Given
    values: np.ndarray[Any, Any] = np.array([4.0, 3.0, 2.0])

    # When
    vector = Vector.from_values(values, F)

    # Then
    assert vector == Vector(4.0, 3.0, 2.0)


def test__from_values__raises_error_on_improper_length():
    # Given
    values = [4.0, 3.0, 2.0, 1.0]

    # When
    with pytest.raises(ValueError) as exception:
        _ = Vector.from_values(values, F)

    # Then
    assert (
        str(exception.value)
        == "expected vector as a three-tuple (x, y, z), got object with length 4"
    )


def test__mul__returns_correct_coordinates():
    # Given
    values = [-1.0, 0.0, 1.0]
    scalar = 2
    vector = Vector.from_values(values, F)

    # When
    result = vector * scalar

    # Then
    assert result == Vector(-2.0, 0.0, 2.0)


def test__mul__commutative():
    # Given
    values = [-1.0, 0.0, 1.0]
    scalar = 2
    vector = Vector.from_values(values, F)

    # When
    result1 = vector * scalar
    result2 = scalar * vector

    # Then
    assert result1 == result2


def test__div__returns_correct_coordinates():
    # Given
    values = [-2.0, 0.0, 2.0]
    vector = Vector.from_values(values, F)
    divisor = 2

    # When
    result = vector / divisor

    # Then
    assert result == Vector(-1.0, 0.0, 1.0)


def test__div__throws_on_divide_by_zero():
    # Given
    values = [-2.0, 0.0, 2.0]
    divisor = 0

    # When
    vector = Vector.from_values(values, F)
    with pytest.raises(Exception) as exception:
        _ = vector / divisor

    # Then
    assert exception.type == ZeroDivisionError
