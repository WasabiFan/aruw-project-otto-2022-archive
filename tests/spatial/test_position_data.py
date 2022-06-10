import math
from typing import Any

import numpy as np
import pytest

from project_otto.spatial import Frame, Position, Vector


class F(Frame):
    """Frame for testing."""

    pass


def test__init__produces_correct_coordinates():
    # Given
    position_0 = Position[F](8, 6, 11)
    position_1 = Position[F](3.0, 4.0, 5.0)

    # Then
    assert position_0.x == 8 and position_0.y == 6 and position_0.z == 11
    assert position_1.x == 3.0 and position_1.y == 4.0 and position_1.z == 5.0


def test__eq__equivalent_points_are_equal():
    # Given
    position_0 = Position[F](4.0, 3.0, 2.0)
    position_1 = Position[F](4, 3, 2)
    position_2 = Position[F](1, 2, 3)

    # Then
    assert position_0 == position_0
    assert position_1 == position_1
    assert position_2 == position_2
    assert position_0 == position_1
    assert position_1 == position_0


def test__eq__distinct_points_are_not_equal():
    # Given
    position_0 = Position[F](4.0, 3.0, 2.0)
    position_1 = Position[F](4, 3, 2)
    position_2 = Position[F](1, 2, 3)

    # Then
    assert position_0 != position_2
    assert position_2 != position_0
    assert position_1 != position_2
    assert position_2 != position_1


def test__repr__position_describes_three_named_coordinates():
    # Given
    position = Position[F](8, 6, 11)

    # Then
    assert position.__repr__() == "Position(x=8.0, y=6.0, z=11.0)"


def test__str__position_describes_three_named_coordinates():
    # Given
    position = Position[F](3, 4, 5)

    # Then
    assert position.__str__() == "Position(x=3.0, y=4.0, z=5.0)"


def test__as_tuple__returns_xyz_tuple():
    # Given
    position = Position[F](4.0, 3.0, 2.0)

    # Then
    assert position.as_tuple() == (4.0, 3.0, 2.0)


def test__from_values__constructs_equivalent_position_from_list():
    # Given
    values = [4.0, 3.0, 2.0]

    # When
    position = Position.from_values(values)

    # Then
    assert position == Position(4.0, 3.0, 2.0)


def test__from_values__constructs_equivalent_position_from_np_array():
    # Given
    values: np.ndarray[Any, Any] = np.array([4.0, 3.0, 2.0])

    # When
    position = Position.from_values(values)

    # Then
    assert position == Position(4.0, 3.0, 2.0)


def test__from_values__raises_error_on_improper_length():
    # Given
    values = [4.0, 3.0, 2.0, 1.0]

    # When
    with pytest.raises(ValueError) as exception:
        _ = Position.from_values(values)

    # Then
    assert (
        str(exception.value)
        == "expected position as a three-tuple (x, y, z), got object with length 4"
    )


def test__add__returns_correct_coordinates():
    # Given
    position_values = [1.0, 2.0, 3.0]
    vector_values = [-1.0, 0.0, 1.0]
    position = Position.from_values(position_values)
    vector = Vector.from_values(vector_values)

    # When
    result = position + vector

    # Then
    assert result == Position(0.0, 2.0, 4.0)


def test__add__commutative():
    # Given
    position_values = [1.0, 2.0, 3.0]
    vector_values = [-1.0, 0.0, 1.0]
    position = Position.from_values(position_values)
    vector = Vector.from_values(vector_values)

    # When
    result1 = position + vector
    result2 = vector + position

    # Then
    assert result1 == result2


def test__sub__vector_returns_correct_coordinates():
    # Given
    position_values = [1.0, 2.0, 3.0]
    vector_values = [-1.0, 0.0, 1.0]
    position = Position.from_values(position_values)
    vector = Vector.from_values(vector_values)

    # When
    result = position - vector

    # Then
    assert result == Position(2.0, 2.0, 2.0)


def test__sub__position_returns_correct_vector():
    # Given
    pos_vals_1 = [1.0, 2.0, 3.0]
    pos_vals_2 = [0.0, 5.0, 1.0]
    pos_1 = Position.from_values(pos_vals_1, F)
    pos_2 = Position.from_values(pos_vals_2, F)

    # When
    result = pos_1 - pos_2

    # Then
    assert result == Vector(1.0, -3.0, 2.0)


@pytest.mark.parametrize("alpha", [0.05, 0.1, 0.2, 0.3, 0.5, 0.8, 0.99])
def test__interpolate__correct_coordinates(alpha: float):
    a: Position[F] = Position(0.0, 0.0, 0.0)
    b: Position[F] = Position(1.0, 2.0, 3.0)

    expected: Position[F] = Position(alpha, 2.0 * alpha, 3.0 * alpha)

    assert Position.interpolate(alpha, (a, b)) == expected


def test__mean__correct_coordinates():
    # Given
    a: Position[F] = Position(1.0, -2.0, 3.0)
    b: Position[F] = Position(0.0, 4.0, 3.0)

    # Then
    assert Position.mean(a, b) == Position[F](0.5, 1.0, 3.0)


def test__distance__correct_value():
    # Given
    a: Position[F] = Position(1.0, -2.0, 3.0)
    b: Position[F] = Position(4.0, 1.0, 6.0)

    # Then
    assert Position.distance(a, b) == math.sqrt(27.0)
