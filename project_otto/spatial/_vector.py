from dataclasses import InitVar, dataclass
from typing import Any, Collection, Generic, Tuple, Type, TypeVar

from ._frame import Frame

InFrame = TypeVar("InFrame", bound="Frame")


@dataclass
class Vector(Generic[InFrame]):
    """
    Represents a three-dimensional non-positional quantity in some specified reference frame.

    Vectors are similar to Positions in structure; they are equivalent to a three-tuple
    ``(x, y, z)``. However, when a transform between spatial reference frames is applied, a Vector's
    overall magnitude is unaffected; only its directionality changes. The magnitude of a Vector is
    assumed to be unrelated to physical distances.

    Vectors are intended to represent measurements such as 3D velocities or accelerations.

    A vector exists in some chosen reference frame. See the documentation for the overall
    "spatial" module for more information.
    """

    x: float
    y: float
    z: float

    # "init-only variable" used as an easy way to supply a type hint in the constructor
    # https://docs.python.org/3/library/dataclasses.html#init-only-variables
    in_frame: InitVar[Type[InFrame]] = Any

    def as_tuple(self) -> Tuple[float, float, float]:
        """
        Return the represented vector as a tuple of the form ``(x, y, z)``.

        This function should be avoided when possible, as it loses frame-correctness guarantees. If
        possible, perform operations via a Transform such that they retain the associated reference
        frame of involved values.
        """
        return (
            self.x,
            self.y,
            self.z,
        )

    @staticmethod
    def from_values(values: Collection[float], in_frame: Type[InFrame] = Any) -> "Vector[InFrame]":
        """
        Construct a Vector from the passed collection of float "values".

        Given values object should be a three-element tuple, list, numpy array, or other iterable
        collection. Provided values are interpreted in the order ``(x, y, z)``.
        """
        if len(values) != 3:
            raise ValueError(
                f"expected vector as a three-tuple (x, y, z), got object with length {len(values)}"
            )

        values_tuple = tuple(values)
        return Vector(values_tuple[0], values_tuple[1], values_tuple[2])
