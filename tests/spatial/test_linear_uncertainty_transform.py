import math
from typing import TypeVar

import numpy as np

from project_otto.spatial import Frame, LinearUncertainty, Orientation, Position, Transform
from tests._test_utils import approx


class TestParentFrame(Frame):
    pass


class TestChildFrame(Frame):
    pass


InFrame = TypeVar("InFrame", bound="Frame")


def test__apply_to_linear_uncertainty__unit_transform_does_nothing():
    # Given
    input = LinearUncertainty[TestParentFrame].from_variances(5, 6, 7)
    transform = Transform[TestParentFrame, TestChildFrame](
        Position(1, 2, 3), Orientation(1, 0, 0, 0)
    )

    # When
    output = transform.apply_to_linear_uncertainty(input)

    # Then
    assert np.array_equal(output.covariance, input.covariance)


def test__apply_to_linear_uncertainty__simple_variance_only_rotation_applies_cleanly():
    # Given
    input = LinearUncertainty[TestParentFrame].from_variances(2, 3, 4)
    transform = Transform[TestParentFrame, TestChildFrame](
        Position(0, 0, 0), Orientation.from_euler_angles(0, 0, math.pi / 2)
    )

    # When
    output = transform.apply_to_linear_uncertainty(input)

    # Then
    assert output.covariance == approx(np.array([[3, 0, 0], [0, 2, 0], [0, 0, 4]]))


def test__apply_to_linear_uncertainty__partial_rotation_adds_covariance():
    # Given
    input = LinearUncertainty[TestParentFrame].from_variances(1, 0, 1)
    transform = Transform[TestParentFrame, TestChildFrame](
        Position(0, 0, 0), Orientation.from_euler_angles(0, 0, math.pi / 4)
    )

    # When
    output = transform.apply_to_linear_uncertainty(input)

    # Then
    assert output.covariance == approx(np.array([[0.5, 0.5, 0], [0.5, 0.5, 0], [0, 0, 1]]))


def test__apply_to_linear_uncertainty__simple_1():
    # Given
    input = LinearUncertainty[TestParentFrame].from_variances(1, 1, 1)
    transform = Transform[TestParentFrame, TestChildFrame](
        Position(0, 0, 0), Orientation.from_euler_angles(0, 0, math.pi / 4)
    )

    # When
    output = transform.apply_to_linear_uncertainty(input)

    # Then
    assert output.covariance == approx(np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]]))


def test__apply_to_linear_uncertainty__simple_2():
    # Given
    input = LinearUncertainty[TestParentFrame].from_variances(1, 0, 0)
    transform = Transform[TestParentFrame, TestChildFrame](
        Position(0, 0, 0), Orientation.from_euler_angles(0, 0, math.pi / 4)
    )

    # When
    output = transform.apply_to_linear_uncertainty(input)

    # Then
    assert output.covariance == approx(np.array([[0.5, 0.5, 0], [0.5, 0.5, 0], [0, 0, 0]]))


def test__apply_to_linear_uncertainty__simple_3():
    # Given
    input = LinearUncertainty[TestParentFrame].from_variances(1, 0, 0)
    transform = Transform[TestParentFrame, TestChildFrame](
        Position(0, 0, 0), Orientation.from_euler_angles(0, 0, math.pi / 6)
    )

    # When
    output = transform.apply_to_linear_uncertainty(input)

    # Then
    sqrt_3_over_4 = math.sqrt(3) / 4
    assert output.covariance == approx(
        np.array([[3 / 4, sqrt_3_over_4, 0], [sqrt_3_over_4, 1 / 4, 0], [0, 0, 0]])
    )


def test__apply_to_linear_uncertainty__inverse_correlation_is_negative():
    # Given
    input = LinearUncertainty[TestParentFrame].from_variances(1, 0, 0)
    transform = Transform[TestParentFrame, TestChildFrame](
        Position(0, 0, 0), Orientation.from_euler_angles(0, 0, -math.pi / 4)
    )

    # When
    output = transform.apply_to_linear_uncertainty(input)

    # Then
    assert output.covariance == approx(np.array([[0.5, -0.5, 0], [-0.5, 0.5, 0], [0, 0, 0]]))
