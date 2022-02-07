from typing import TypeVar

from numpy.testing import assert_array_almost_equal

from project_otto.spatial import Frame, Orientation, Position, Transform


class TestParentFrame(Frame):
    pass


class TestChildFrame(Frame):
    pass


class TestIntermediateFrame(Frame):
    pass


InFrame = TypeVar("InFrame", bound="Frame")


def assert_approx_equal(a: Position[InFrame], b: Position[InFrame]):
    assert_array_almost_equal([a.x, a.y, a.z], [b.x, b.y, b.z])


def test__transform_compose__rotation_only_works():
    # Given
    # random transforms with arbitrarily chosen rotation and translation
    transform_a = Transform(
        Position[TestParentFrame](0, 0, 0),
        Orientation[TestParentFrame].from_euler_angles(34, 175, 58),
        TestParentFrame,
        TestIntermediateFrame,
    )
    transform_b = Transform(
        Position[TestIntermediateFrame](0, 0, 0),
        Orientation[TestIntermediateFrame].from_euler_angles(73, -12, -230),
        TestIntermediateFrame,
        TestChildFrame,
    )
    input_pos = Position(11, 9, 6, TestParentFrame)

    # When
    composed_transform = transform_a.compose(transform_b)
    composed_output_pos = composed_transform.apply_to_position(input_pos)

    manual_output_pos = transform_b.apply_to_position(transform_a.apply_to_position(input_pos))

    # Then
    assert_approx_equal(composed_output_pos, manual_output_pos)


def test__transform_compose__rotation_and_translation_works():
    # Given
    # random transforms with arbitrarily chosen rotation and translation
    transform_a = Transform(
        Position[TestParentFrame](2, 12, -4),
        Orientation[TestParentFrame].from_euler_angles(34, 175, 58),
        TestParentFrame,
        TestIntermediateFrame,
    )
    transform_b = Transform(
        Position[TestIntermediateFrame](-3.5, 5, 2),
        Orientation[TestIntermediateFrame].from_euler_angles(73, -12, -230),
        TestIntermediateFrame,
        TestChildFrame,
    )
    input_pos = Position(11, 9, 6, TestParentFrame)

    # When
    composed_transform = transform_a.compose(transform_b)
    composed_output_pos = composed_transform.apply_to_position(input_pos)

    manual_output_pos = transform_b.apply_to_position(transform_a.apply_to_position(input_pos))

    # Then
    assert_approx_equal(composed_output_pos, manual_output_pos)
