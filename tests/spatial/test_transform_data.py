import math

import pytest

from project_otto.config_deserialization import load_from_config_object
from project_otto.spatial import Frame, Orientation, Position, Transform


class F(Frame):
    """Frame for testing."""

    pass


def test__transform_constructor__constructs_from_objects():
    # Given
    trans = Position[F](1, 2, 3)
    rot = Orientation[F](1, 0, 0, 0)

    # When
    transform = Transform[F, F](trans, rot)

    # Then
    assert transform.translation == trans
    assert transform.rotation == rot


def test__config_deserialize_succeeds():
    # Given
    value = {
        "translation": [-0.5, 1.2, 3.4],
        "rotation": [math.pi, math.pi / 2, 0.0],
    }

    # When
    result = load_from_config_object(value, Transform[F, F])

    # Then
    assert isinstance(result, Transform)
    assert result.translation == Position(-0.5, 1.2, 3.4)
    assert result.rotation.as_tuple() == pytest.approx((0, 0.707107, 0, -0.707107))
