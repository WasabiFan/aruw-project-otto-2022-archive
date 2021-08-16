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


def test__apply_to_position__unit_transform_does_nothing():
    # Given
    input_pos = Position(5, 6, 7, TestParentFrame)
    transform = Transform(
        Position(0, 0, 0), Orientation(1, 0, 0, 0), TestParentFrame, TestChildFrame
    )

    # When
    output_pos = transform.apply_to_position(input_pos)

    # Then
    assert output_pos == input_pos


def test__apply_to_position__translation_only_transform_is_correct():
    # Given
    input_pos = Position(3, 3, 3, TestParentFrame)
    transform = Transform(
        Position(1, 2, 3), Orientation(1, 0, 0, 0), TestParentFrame, TestChildFrame
    )

    # When
    output_pos = transform.apply_to_position(input_pos)

    # Then
    assert output_pos == Position(2, 1, 0)


def test__apply_to_position__point_at_child_frame_origin_returns_zero():
    # Given
    input_pos = Position(3, 4, 5, TestParentFrame)
    transform = Transform(
        Position(3, 4, 5), Orientation(1, 0, 0, 0), TestParentFrame, TestChildFrame
    )

    # When
    output_pos = transform.apply_to_position(input_pos)

    # Then
    assert output_pos == Position(0, 0, 0)


def test__apply_to_position__rotation_for_point_at_child_frame_origin_has_no_effect():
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

    # Then
    assert output_pos == Position(0, 0, 0)


def test__apply_to_position__90_degrees_about_x_axis_rotates_correctly():
    # Given
    input_pos = Position(6, 5, 4, TestParentFrame)
    # rotated 90 degrees about X axis
    transform = Transform(
        Position(1, 2, 3), Orientation(0.7071068, 0.7071068, 0, 0), TestParentFrame, TestChildFrame
    )

    # When
    output_pos = transform.apply_to_position(input_pos)

    # Then
    assert_approx_equal(output_pos, Position(5, 1, -3))


def test__apply_to_position__rotation_more_than_90_negative_rotates_correctly():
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
