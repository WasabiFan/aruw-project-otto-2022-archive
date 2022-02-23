import pytest

from project_otto.geometry import Point, Rectangle


def test__init__rectangle_create():
    # Given
    rectangle_0 = Rectangle(3, 4, 8, 6)
    rectangle_1 = Rectangle(3.0, 6.0, 4.0, 8.0)

    # Then
    assert rectangle_0.x0 == 3
    assert rectangle_0.y0 == 4
    assert rectangle_0.x1 == 8
    assert rectangle_0.y1 == 6

    assert rectangle_1.x0 == 3.0
    assert rectangle_1.y0 == 6.0
    assert rectangle_1.x1 == 4.0
    assert rectangle_1.y1 == 8.0


def test__init__rectangle_eq():
    # Given
    rectangle_0 = Rectangle(3, 4, 8, 6)
    rectangle_1 = Rectangle(3.0, 4.0, 8.0, 6.0)
    rectangle_2 = Rectangle(3, 6, 4, 8)

    # Then
    assert rectangle_0 == rectangle_0
    assert rectangle_1 == rectangle_1
    assert rectangle_2 == rectangle_2
    assert rectangle_0 == rectangle_1
    assert rectangle_1 == rectangle_0

    assert rectangle_0 != rectangle_2
    assert rectangle_1 != rectangle_2
    assert rectangle_2 != rectangle_0
    assert rectangle_2 != rectangle_1


def test__repr__rectangle_repr():
    # Given
    rectangle = Rectangle(3, 4, 8, 6)

    # Then
    assert rectangle.__repr__() == "Rectangle(x0=3, y0=4, x1=8, y1=6)"


def test__init__rectangle_str():
    # Given
    rectangle = Rectangle(3, 4, 8, 6)

    # Then
    assert rectangle.__str__() == "Rectangle(x0=3, y0=4, x1=8, y1=6)"


def test__from_point__rectangle_from_point():
    # Given
    point = Point(400, 300)
    width = 800
    height = 600

    # When
    rectangle = Rectangle.from_point(point, width, height)

    # Then
    assert rectangle.top_left == point
    assert rectangle.height == height
    assert rectangle.width == width


def test__height__rectangle_height():
    # Given
    rectangle = Rectangle(3, 4, 8, 6)

    # Then
    assert rectangle.height == 2


def test__width__rectangle_width():
    # Given
    rectangle = Rectangle(3, 4, 8, 6)

    # Then
    assert rectangle.width == 5


def test__init__flipped_x_throws():
    # When
    with pytest.raises(ValueError) as exception:
        _ = Rectangle(8, 4, 3, 6)

    # Then
    assert str(exception.value) == "Expected x0 < x1, got x0 = 8, x1 = 3"


def test__init__flipped_y_throws():
    # When
    with pytest.raises(ValueError) as exception:
        _ = Rectangle(3, 6, 8, 4)

    # Then
    assert str(exception.value) == "Expected y0 < y1, got y0 = 6, y1 = 4"


def test__center__int_rectangle_returns_float():
    # Given
    rectangle = Rectangle(3, 4, 8, 6)
    correct = Point(5.5, 5.0)

    # Then
    assert rectangle.center == correct


def test__center__float_rectangle_returns_float():
    # Given
    rectangle = Rectangle(3.0, 4.0, 8.0, 6.0)
    correct = Point(5.5, 5.0)

    # Then
    assert rectangle.center == correct


def test__area__float_rectangle_returns_correct_value():
    # Given
    rectangle = Rectangle(3.0, 4.0, 8.0, 6.0)
    correct = 10.0

    # Then
    assert rectangle.area == correct


def test__area__int_rectangle_returns_correct_value():
    # Given
    rectangle = Rectangle(3, 4, 8, 6)
    correct = 10

    # Then
    assert rectangle.area == correct


def test__iou__int_rectangle_returns_correct_value():
    # Given
    a = Rectangle(3, 4, 8, 6)
    b = Rectangle(4, 5, 5, 7)
    intersection_area = 1
    union_area = 11
    correct = intersection_area / union_area

    # Then
    assert Rectangle.iou(a, b) == correct


def test__iou__float_rectangle_returns_correct_value():
    # Given
    a = Rectangle(3.0, 4.0, 8.0, 6.0)
    b = Rectangle(4.0, 5.0, 5.0, 7.0)
    intersection_area = 1.0
    union_area = 11.0
    correct = intersection_area / union_area

    # Then
    assert Rectangle.iou(a, b) == correct
