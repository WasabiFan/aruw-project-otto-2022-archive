from typing import TypeVar

from numpy.testing import assert_array_almost_equal

from project_otto.spatial import Frame, Position, Vector

InFrame = TypeVar("InFrame", bound="Frame")


def assert_positions_approx_equal(a: Position[InFrame], b: Position[InFrame]):
    assert_array_almost_equal([a.x, a.y, a.z], [b.x, b.y, b.z])


def assert_vectors_approx_equal(a: Vector[InFrame], b: Vector[InFrame]):
    assert_array_almost_equal([a.x, a.y, a.z], [b.x, b.y, b.z])
