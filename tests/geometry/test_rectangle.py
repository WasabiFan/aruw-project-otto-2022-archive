from project_otto.geometry import Point, Rectangle


def test_rectangle_create():
    rectangle_0 = Rectangle(3, 4, 8, 6)
    rectangle_1 = Rectangle(3.0, 6.0, 4.0, 8.0)
    assert rectangle_0.x0 == 3
    assert rectangle_0.y0 == 4
    assert rectangle_0.x1 == 8
    assert rectangle_0.y1 == 6

    assert rectangle_1.x0 == 3.0
    assert rectangle_1.y0 == 6.0
    assert rectangle_1.x1 == 4.0
    assert rectangle_1.y1 == 8.0


def test_rectangle_eq():
    rectangle_0 = Rectangle(3, 4, 8, 6)
    rectangle_1 = Rectangle(3.0, 4.0, 8.0, 6.0)
    rectangle_2 = Rectangle(3, 6, 4, 8)
    assert rectangle_0 == rectangle_0
    assert rectangle_1 == rectangle_1
    assert rectangle_2 == rectangle_2
    assert rectangle_0 == rectangle_1
    assert rectangle_1 == rectangle_0

    assert rectangle_0 != rectangle_2
    assert rectangle_1 != rectangle_2
    assert rectangle_2 != rectangle_0
    assert rectangle_2 != rectangle_1


def test_rectangle_repr():
    rectangle = Rectangle(3, 4, 8, 6)
    assert rectangle.__repr__() == "Rectangle(x0=3, y0=4, x1=8, y1=6)"


def test_rectangle_str():
    rectangle = Rectangle(3, 4, 8, 6)
    assert rectangle.__str__() == "Rectangle(x0=3, y0=4, x1=8, y1=6)"


def test_rectangle_from_point():
    point = Point(400, 300)
    width = 800
    height = 600
    rectangle = Rectangle.from_point(point, width, height)
    assert rectangle.top_left == point
    assert rectangle.height == height
    assert rectangle.width == width


def test_rectangle_height():
    rectangle = Rectangle(3, 4, 8, 6)
    assert rectangle.height == 2


def test_rectangle_width():
    rectangle = Rectangle(3, 4, 8, 6)
    assert rectangle.width == 5


def test__int_rectangle_center():
    rectangle = Rectangle(3, 4, 8, 6)
    correct = Point(5.5, 5.0)
    assert rectangle.center == correct


def test__float_rectangle_center():
    rectangle = Rectangle(3.0, 4.0, 8.0, 6.0)
    correct = Point(5.5, 5.0)
    assert rectangle.center == correct
