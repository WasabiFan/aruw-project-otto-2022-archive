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


def test__transform_get_inverse__unit_transform_does_nothing():
    # Given
    input_vec = Vector(5, 6, 7, TestParentFrame)
    transform = Transform(
        Position(0, 0, 0), Orientation(1, 0, 0, 0), TestParentFrame, TestChildFrame
    )

    # When
    output_vec = transform.apply_to_vector(input_vec)
    transform_inverse: Transform[TestChildFrame, TestParentFrame] = transform.get_inverse()
    inversed_vec: Vector[TestParentFrame] = transform_inverse.apply_to_vector(output_vec)

    # Then
    assert_approx_equal(input_vec, inversed_vec)


def test__transform_get_inverse__90_degrees_x_axis_with_non_normed_quaternion_inverses_correctly():
    # Given
    input_vec = Vector(1, 2, 3, TestParentFrame)
    # positive 90 deg about the X axis
    transform = Transform(
        Position(0, 0, 0), Orientation(0.7071068, 0.7071068, 0, 0), TestParentFrame, TestChildFrame
    )

    # When
    output_vec = transform.apply_to_vector(input_vec)
    transform_inverse: Transform[TestChildFrame, TestParentFrame] = transform.get_inverse()
    inversed_vec: Vector[TestParentFrame] = transform_inverse.apply_to_vector(output_vec)

    # Then
    assert_approx_equal(input_vec, inversed_vec)


def test__transform_get_inverse__90_degrees_y_axis_with_non_normed_quaternion_inverses_correctly():
    # Given
    input_vec = Vector(5, 6, 7, TestParentFrame)
    # positive 90 deg about the Y axis
    transform = Transform(
        Position(0, 0, 0), Orientation(0.7071068, 0, 0.7071068, 0), TestParentFrame, TestChildFrame
    )

    # When
    output_vec = transform.apply_to_vector(input_vec)
    transform_inverse: Transform[TestChildFrame, TestParentFrame] = transform.get_inverse()
    inversed_vec: Vector[TestParentFrame] = transform_inverse.apply_to_vector(output_vec)

    # Then
    assert_approx_equal(input_vec, inversed_vec)


def test__transform_get_inverse__90_degrees_z_axis_with_non_normed_quaternion_inverses_correctly():
    # Given
    input_vec = Vector(5, 6, 7, TestParentFrame)
    # positive 90 deg about the Z axis
    transform = Transform(
        Position(0, 0, 0), Orientation(0.7071068, 0, 0, 0.7071068), TestParentFrame, TestChildFrame
    )

    # When
    output_vec = transform.apply_to_vector(input_vec)
    transform_inverse: Transform[TestChildFrame, TestParentFrame] = transform.get_inverse()
    inversed_vec: Vector[TestParentFrame] = transform_inverse.apply_to_vector(output_vec)

    # Then
    assert_approx_equal(input_vec, inversed_vec)


def test__transform_get_inverse__rotation_more_than_90_negative_inverses_correctly():
    # Given
    input_vec = Vector(1, 1, 1, TestParentFrame)
    # negative 135 deg about the Y axis
    transform = Transform(
        Position(0, 0, 0), Orientation(0.3826834, 0, -0.9238795, 0), TestParentFrame, TestChildFrame
    )

    # When
    output_vec = transform.apply_to_vector(input_vec)
    transform_inverse: Transform[TestChildFrame, TestParentFrame] = transform.get_inverse()
    inversed_vec: Vector[TestParentFrame] = transform_inverse.apply_to_vector(output_vec)

    # Then
    assert_approx_equal(input_vec, inversed_vec)


def test__transform_get_inverse__90_degrees_x_axis_negative_initial_vector_inverses_correctly():
    # Given
    input_vec = Vector(-4, 2, -10, TestParentFrame)
    # positive 90 deg about the X axis
    transform = Transform(
        Position(0, 0, 0), Orientation(0.7071068, 0.7071068, 0, 0), TestParentFrame, TestChildFrame
    )

    # When
    output_vec = transform.apply_to_vector(input_vec)
    transform_inverse: Transform[TestChildFrame, TestParentFrame] = transform.get_inverse()
    inversed_vec: Vector[TestParentFrame] = transform_inverse.apply_to_vector(output_vec)

    # Then
    assert_approx_equal(input_vec, inversed_vec)


def test__transform_get_inverse__rotation_and_translation_inverse_works():
    # Given
    input_vec = Vector(11, 9, 6, TestParentFrame)

    # random transform with arbitrarily chosen rotation and translation
    transform = Transform(
        Position(23, 7, 1),
        Orientation(0.43264573, 0.29165372, -0.9238795, 0),
        TestParentFrame,
        TestChildFrame,
    )

    # When
    output_vec = transform.apply_to_vector(input_vec)
    transform_inverse: Transform[TestChildFrame, TestParentFrame] = transform.get_inverse()
    inversed_vec: Vector[TestParentFrame] = transform_inverse.apply_to_vector(output_vec)

    # Then
    assert_approx_equal(input_vec, inversed_vec)
