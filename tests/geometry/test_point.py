from project_otto.geometry import Point


def test__init__point_create():
    # Given
    point_0 = Point(8, 6)
    point_1 = Point(3.0, 4.0)

    # Then
    assert point_0.x == 8 and point_0.y == 6
    assert point_1.x == 3.0 and point_1.y == 4.0


def test__init__point_eq():
    # Given
    point_0 = Point(4.0, 3.0)
    point_1 = Point(4, 3)
    point_2 = Point(1, 2)

    # Then
    assert point_0 == point_0
    assert point_1 == point_1
    assert point_2 == point_2
    assert point_0 == point_1
    assert point_1 == point_0
    assert point_0 != point_2
    assert point_2 != point_0
    assert point_1 != point_2
    assert point_2 != point_1


def test__repr__point_repr():
    # Given
    point = Point(8, 6)

    # Then
    assert point.__repr__() == "Point(x=8, y=6)"


def test__str__point_str():
    # Given
    point = Point(3, 4)

    # Then
    assert point.__str__() == "Point(x=3, y=4)"
