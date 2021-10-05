import math
from typing import TypeVar

from numpy.testing import assert_array_almost_equal

from project_otto.spatial import Frame, Orientation, Position, Transform, Vector


class TestParentFrame(Frame):
    pass


class TestChildFrame(Frame):
    pass


InFrame = TypeVar("InFrame", bound="Frame")


def assert_approx_equal(a: Vector[InFrame], b: Vector[InFrame]):
    assert_array_almost_equal([a.x, a.y, a.z], [b.x, b.y, b.z])


def test__apply_to_vector__unit_transform_has_no_effect():
    # Given
    input_vec = Vector(5, 6, 7, TestParentFrame)
    transform = Transform(
        Position(0, 0, 0), Orientation(1, 0, 0, 0), TestParentFrame, TestChildFrame
    )

    # When
    output_vec = transform.apply_to_vector(input_vec)

    # Then
    assert output_vec == input_vec


def test__apply_to_vector__zero_vector_unchanged():
    # Given
    input_vec = Vector(0, 0, 0, TestParentFrame)
    transform = Transform(
        Position(3, 22, -4),
        Orientation(0.3481553, 0.522233, 0.6963106, 0.3481553),
        TestParentFrame,
        TestChildFrame,
    )

    # When
    output_vec = transform.apply_to_vector(input_vec)

    # Then
    assert output_vec == input_vec


def test__apply_to_vector__translation_only_transform_has_no_effect():
    # Given
    input_vec = Vector(3, 4, 5, TestParentFrame)
    transform = Transform(
        Position(1, 2, 3), Orientation(1, 0, 0, 0), TestParentFrame, TestChildFrame
    )

    # When
    output_vec = transform.apply_to_vector(input_vec)

    # Then
    # translation _does not_ affect Vectors
    assert output_vec == input_vec


def test__apply_to_vector__90_degrees_about_x_axis_rotates_correctly():
    # Given
    input_vec = Vector(1, 2, 3, TestParentFrame)
    # positive 90 deg about the X axis
    transform = Transform(
        Position(0, 0, 0), Orientation(0.7071068, 0.7071068, 0, 0), TestParentFrame, TestChildFrame
    )

    # When
    output_vec = transform.apply_to_vector(input_vec)

    # Then
    assert_approx_equal(output_vec, Vector(1, 3, -2))


def test__apply_to_vector__90_degrees_about_x_axis_with_non_normed_quaternion_rotates_correctly():
    # Given
    input_vec = Vector(1, 2, 3, TestParentFrame)
    # positive 90 deg about the X axis
    transform = Transform(
        Position(0, 0, 0),
        Orientation(0.7071068 * 1.5, 0.7071068 * 1.5, 0, 0),
        TestParentFrame,
        TestChildFrame,
    )

    # When
    output_vec = transform.apply_to_vector(input_vec)

    # Then
    assert_approx_equal(output_vec, Vector(1, 3, -2))


def test__apply_to_vector__90_degrees_about_y_axis_rotates_correctly():
    # Given
    input_vec = Vector(1, 2, 3, TestParentFrame)
    # positive 90 deg about the Y axis
    transform = Transform(
        Position(0, 0, 0), Orientation(0.7071068, 0, 0.7071068, 0), TestParentFrame, TestChildFrame
    )

    # When
    output_vec = transform.apply_to_vector(input_vec)

    # Then
    assert_approx_equal(output_vec, Vector(-3, 2, 1))


def test__apply_to_vector__90_degrees_about_z_axis_rotates_correctly():
    # Given
    input_vec = Vector(1, 2, 3, TestParentFrame)
    # positive 90 deg about the Z axis
    transform = Transform(
        Position(0, 0, 0), Orientation(0.7071068, 0, 0, 0.7071068), TestParentFrame, TestChildFrame
    )

    # When
    output_vec = transform.apply_to_vector(input_vec)

    # Then
    assert_approx_equal(output_vec, Vector(2, -1, 3))


def test__apply_to_vector__rotation_more_than_90_negative_rotates_correctly():
    # Given
    input_vec = Vector(1, 1, 1, TestParentFrame)
    # negative 135 deg about the Y axis
    transform = Transform(
        Position(0, 0, 0), Orientation(0.3826834, 0, -0.9238795, 0), TestParentFrame, TestChildFrame
    )

    # When
    output_vec = transform.apply_to_vector(input_vec)

    # Then
    assert_approx_equal(output_vec, Vector(0, 1, -math.sqrt(2)))


def test__apply_to_vector__90_degrees_about_x_axis_with_negative_initial_vector_rotates_correctly():
    # Given
    input_vec = Vector(1, -2, 3, TestParentFrame)
    # positive 90 deg about the X axis
    transform = Transform(
        Position(0, 0, 0), Orientation(0.7071068, 0.7071068, 0, 0), TestParentFrame, TestChildFrame
    )

    # When
    output_vec = transform.apply_to_vector(input_vec)

    # Then
    assert_approx_equal(output_vec, Vector(1, 3, 2))
