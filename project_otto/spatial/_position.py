from dataclasses import InitVar, dataclass
from typing import Any, Collection, Generic, Tuple, Type, TypeVar

from ._frame import Frame

InFrame = TypeVar("InFrame", bound="Frame")


@dataclass
class Position(Generic[InFrame]):
    """
    Represents a point in 3D space.

    Points are described by a three-tuple ``(x, y, z)``.

    A point exists in some chosen reference frame. See the documentation for the overall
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
        Return the represented position as a tuple of the form ``(x, y, z)``.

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
    def from_values(
        values: Collection[float], in_frame: Type[InFrame] = Any
    ) -> "Position[InFrame]":
        """
        Construct a Position from the passed collection of float "values".

        Given values object should be a three-element tuple, list, numpy array, or other iterable
        collection. Provided values are interpreted in the order ``(x, y, z)``.
        """
        if len(values) != 3:
            raise ValueError(
                "expected position as a three-tuple (x, y, z), "
                + f"got object with length {len(values)}"
            )

        values_tuple = tuple(values)
        return Position(values_tuple[0], values_tuple[1], values_tuple[2])
