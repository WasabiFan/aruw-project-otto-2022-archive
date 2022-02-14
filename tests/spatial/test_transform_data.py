from project_otto.spatial import Frame, Orientation, Position, Transform


class F(Frame):
    """Frame for testing."""

    pass


def test__transform_constructor__constructs_from_objects():
    # Given
    trans = Position(1, 2, 3, F)
    rot = Orientation(1, 0, 0, 0, F)

    # When
    transform = Transform[F, F](trans, rot)

    # Then
    assert transform.translation == trans
    assert transform.rotation == rot
