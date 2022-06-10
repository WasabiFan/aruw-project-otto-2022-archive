import logging
from typing import Any, Collection, Generic, Tuple, Type, TypeVar, overload

import numpy as np
import numpy.typing as npt

from ._frame import Frame

InFrame = TypeVar("InFrame", bound="Frame")

# Ideally, we'd more strongly type NumPy arrays. However, there isn't a clear way to do this
# "correctly" while taking np arrays as inputs which might have arbitrary type.
NpArray = npt.NDArray[np.float32]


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

    Args:
        x: X-coordinate of this Vector
        y: Y-coordinate of this Vector
        z: Z-coordinate of this Vector
    """

    data: NpArray

    @overload
    def __init__(self, x: float, y: float, z: float):
        ...

    @overload
    def __init__(self, data: NpArray):
        ...

    def __init__(self, *args: Any, **kwargs: Any):
        if len(args) == 0:
            if set(kwargs.keys()) == {"data"}:
                self._init_from_np_array(**kwargs)
            elif set(kwargs.keys()) == {"x", "y", "z"}:
                self._init_from_values(**kwargs)
            else:
                raise ValueError(f"Got unexpected kwargs: {kwargs}")
        elif len(args) == 1:
            (data,) = args
            self._init_from_np_array(data)
        elif len(args) == 3:
            x, y, z = args
            self._init_from_values(x, y, z)
        else:
            raise ValueError("Function requires either one NumPy array or three components.")

    def _init_from_values(self, x: float, y: float, z: float):
        self.data = np.array([x, y, z], dtype=np.float32)

    def _init_from_np_array(self, data: NpArray):
        self.data = data

    def as_tuple(self) -> Tuple[float, float, float]:
        """
        Extract the raw values associated with this Vector.

        This function should be avoided when possible, as it loses frame-correctness guarantees. If
        possible, perform operations via a Transform such that they retain the associated reference
        frame of involved values.

        Returns:
            Return the represented vector as a tuple of the form ``(x, y, z)``.
        """
        return tuple(self.data)

    @staticmethod
    def from_values(values: Collection[float], in_frame: Type[InFrame] = Any) -> "Vector[InFrame]":
        """
        Construct a Vector from the passed collection of float "values".

        Args:
            values: a three-element tuple, list, numpy array, or other iterable collection. Provided
                values are interpreted in the order ``(x, y, z)``.
            in_frame: An optional type hint (class type) to constrain the frame of the returned
                Position.
        """
        if len(values) != 3:
            raise ValueError(
                f"expected vector as a three-tuple (x, y, z), got object with length {len(values)}"
            )
        return Vector(*values)

    def __eq__(self, other: Any) -> bool:
        """
        Overloads the __eq__ method.

        Checks tuple equality because np.array([1]) == 1.
        """
        if not isinstance(other, self.__class__):
            return NotImplemented
        return self.as_tuple() == other.as_tuple()

    def __add__(self, vector: Any) -> "Vector[InFrame]":
        """
        Returns the Vector given by adding a given Vector ``vector`` to this Vector.

        Args:
            vector: the Vector to add to this vector

        Returns:
            The resulting vector of adding the Vector ``vector`` to this Vector.

        """
        if not isinstance(vector, Vector):
            return NotImplemented
        return Vector(self.data + vector.data)

    def __sub__(self, vector: "Vector[InFrame]") -> "Vector[InFrame]":
        """
        Returns the Vector given by subtracting a given Vector ``vector`` to this Vector.

        Args:
            vector: the Vector to subtract from this vector.

        Returns:
            The resulting vector.
        """
        return Vector(self.data - vector.data)

    def __mul__(self, scalar: float) -> "Vector[InFrame]":
        """
        Returns the Vector given by element-wise multiplication.

        Args:
            scalar: the magnitude to scale this Vector by.
        Returns:
            The resulting Vector given by scalaing all 3 coordinates of this Vector by ''scalar``.

        """
        return Vector(scalar * self.data)

    def __rmul__(self, scalar: float) -> "Vector[InFrame]":
        """
        Commutative mirror of ``__mul__``.
        """
        return self * scalar

    def __truediv__(self, divisor: float) -> "Vector[InFrame]":
        """
        Returns the Vector given by element-wise division.

        Args:
            divisor: the (non-zero) magnitude to divide all coordinates of this Vector by.
        Returns:
            The resulting Vector given by dividing all 3 coordinates of this Vector by ``divisor``.

        """
        if divisor == 0:
            raise ZeroDivisionError()
        return Vector(self.data / divisor)

    def __repr__(self):
        """
        Returns a representation of the Vector object in question.
        """
        return str(self)

    def __str__(self):
        """
        Returns a representation of the Vector object in question.
        """
        return f"""Vector(x={self.x}, y={self.y}, z={self.z})"""

    def magnitude(self) -> float:
        """
        Returns the magnitude of this vector.
        """
        return float(np.linalg.norm(self.data))

    def unit(self) -> "Vector[InFrame]":
        """
        Returns the unit vector in the direction of self.
        """
        if self.magnitude() == 0:
            logging.error("Attempted to get unit vector of zero vector.")
            return Vector(1, 0, 0)
        return self / self.magnitude()

    @property
    def x(self) -> float:
        """
        Returns: x.
        """
        return self.data[0]

    @property
    def y(self) -> float:
        """
        Returns: y.
        """
        return self.data[1]

    @property
    def z(self) -> float:
        """
        Returns: z.
        """
        return self.data[2]
