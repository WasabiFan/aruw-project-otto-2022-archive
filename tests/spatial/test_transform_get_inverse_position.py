import math
from typing import TypeVar

from numpy.testing import assert_array_almost_equal

from project_otto.spatial import Frame, Orientation, Position, Transform


class TestParentFrame(Frame):
    pass


class TestChildFrame(Frame):
    pass


InFrame = TypeVar("InFrame", bound="Frame")


def assert_approx_equal(a: Position[InFrame], b: Position[InFrame]):
    assert_array_almost_equal([a.x, a.y, a.z], [b.x, b.y, b.z])


def test__transform_provider_get_inverse__translation():
    # Given
    input_pos = Position(4, 8, 5, TestParentFrame)
    # no rotation with only translation
    transform = Transform(
        Position(1, 2, 3), Orientation(1, 0, 0, 0), TestParentFrame, TestChildFrame
    )

    # When
    output_pos = transform.apply_to_position(input_pos)
    transform_inverse: Transform[TestChildFrame, TestParentFrame] = transform.get_inverse()
    inversed_pos: Position[TestParentFrame] = transform_inverse.apply_to_position(output_pos)

    # Then
    assert_approx_equal(input_pos, inversed_pos)


def test__transform_get_inverse_rotation():
    # Given
    input_pos = Position(4, 8, 5, TestParentFrame)
    # no rotation with random rotation
    transform = Transform(
        Position(0, 0, 0),
        Orientation(0.33281553, 0.522233, 0.6963106, 0.2451553),
        TestParentFrame,
        TestChildFrame,
    )

    # When
    output_pos = transform.apply_to_position(input_pos)
    transform_inverse: Transform[TestChildFrame, TestParentFrame] = transform.get_inverse()
    inversed_pos: Position[TestParentFrame] = transform_inverse.apply_to_position(output_pos)

    # Then
    assert_approx_equal(input_pos, inversed_pos)


def test__transform_get_inverse__rotation_90_degrees_x_axis_inversed_correctly():
    # Given
    input_pos = Position(4, 8, 5, TestParentFrame)
    # rotated 90 degrees about X axis
    transform = Transform(
        Position(1, 2, 3), Orientation(0.7071068, 0.7071068, 0, 0), TestParentFrame, TestChildFrame
    )

    # When
    output_pos = transform.apply_to_position(input_pos)
    transform_inverse: Transform[TestChildFrame, TestParentFrame] = transform.get_inverse()
    inversed_pos: Position[TestParentFrame] = transform_inverse.apply_to_position(output_pos)

    # Then
    assert_approx_equal(input_pos, inversed_pos)


def test__transform_get_inverse__rotation_more_than_90_negative_inverses_correctly():
    # Given
    input_pos = Position(4, 8, 5, TestParentFrame)
    # negative 135 deg about the Y axis
    transform = Transform(
        Position(1, 2, 3), Orientation(0.3826834, 0, -0.9238795, 0), TestParentFrame, TestChildFrame
    )

    # When
    output_pos = transform.apply_to_position(input_pos)
    transform_inverse: Transform[TestChildFrame, TestParentFrame] = transform.get_inverse()
    inversed_pos: Position[TestParentFrame] = transform_inverse.apply_to_position(output_pos)

    # Then
    assert_approx_equal(input_pos, inversed_pos)


def test__transform_get_inverse__inverse_point_at_child_frame_origin():
    # Given
    input_pos = Position(3, 4, 5, TestParentFrame)
    transform = Transform(
        Position(3, 4, 5),
        Orientation(0.3481553, 0.522233, 0.6963106, 0.3481553),
        TestParentFrame,
        TestChildFrame,
    )

    # When
    output_pos = transform.apply_to_position(input_pos)
    transform_inverse: Transform[TestChildFrame, TestParentFrame] = transform.get_inverse()
    inversed_pos: Position[TestParentFrame] = transform_inverse.apply_to_position(output_pos)

    # Then
    assert_approx_equal(input_pos, inversed_pos)


def test__transform_get_inverse__rotation_and_translation_inverse_works():
    # Given
    input_pos = Position(11, 9, 6, TestParentFrame)

    # random transform with arbitrarily chosen rotation and translation
    transform = Transform(
        Position(23, 7, 1),
        Orientation(0.43264573, 0.29165372, -0.9238795, 0),
        TestParentFrame,
        TestChildFrame,
    )

    # When
    output_pos = transform.apply_to_position(input_pos)
    transform_inverse: Transform[TestChildFrame, TestParentFrame] = transform.get_inverse()
    inversed_pos: Position[TestParentFrame] = transform_inverse.apply_to_position(output_pos)

    # Then
    assert_approx_equal(input_pos, inversed_pos)


def test__transform_get_inverse__degenerate_cases():
    # Confirms that output is some particular value to catch degenerate cases

    # Given
    input_pos = Position(2, 3, 4, TestParentFrame)
    # negative 135 deg about the Y axis
    transform = Transform(
        Position(1, 2, 3), Orientation(0.3826834, 0, -0.9238795, 0), TestParentFrame, TestChildFrame
    )

    # When
    output_pos = transform.apply_to_position(input_pos)

    # Then
    assert_approx_equal(output_pos, Position(0, 1, -math.sqrt(2)))
