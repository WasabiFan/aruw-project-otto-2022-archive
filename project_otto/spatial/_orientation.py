from dataclasses import dataclass
from typing import Any, Collection, Generic, Tuple, Type, TypeVar, overload

import numpy as np
import numpy.typing as npt
import quaternion  # type: ignore
import transforms3d  # type: ignore

from project_otto.config_deserialization import PrimitiveConfigType
from project_otto.config_deserialization.utilities import assert_is_list

from ._frame import Frame

# Ideally, we'd more strongly type NumPy arrays. However, there isn't a clear way to do this
# "correctly" while taking np arrays as inputs which might have arbitrary type.
NpArray = npt.NDArray[Any]


InFrame = TypeVar("InFrame", bound="Frame")
NewInFrame = TypeVar("NewInFrame", bound="Frame")


class Orientation(Generic[InFrame]):
    """
    Represents an orientation as a unit quaternion.

    Equivalently, represents a rotation relative to the parent frame.

    Quaternions are defined as a ``(w, x, y, z)`` tuple. The internal representation is always kept
    in normalized form, and thus constructing an Orientation object may alter the component values
    in order to ensure the result is a unit quaternion.

    Args:
        w: *w* component of the quaternion representation of this Orientation.
        x: *x* component of the quaternion representation of this Orientation.
        y: *y* component of the quaternion representation of this Orientation.
        z: *z* component of the quaternion representation of this Orientation.
    """

    quaternion: Any

    @overload
    def __init__(self, w: float, x: float, y: float, z: float):
        ...

    @overload
    def __init__(self, data: npt.NDArray[np.float64]):
        ...

    def __init__(self, *args: Any, **kwargs: Any):
        if len(args) == 0:
            if set(kwargs.keys()) == {"data"}:
                self._init_from_np_array(**kwargs)
            elif set(kwargs.keys()) == {"w", "x", "y", "z"}:
                self._init_from_values(**kwargs)
            else:
                raise ValueError(f"Got unexpected kwargs: {kwargs}")
        elif len(args) == 1:
            (data,) = args
            self._init_from_np_array(data)
        elif len(args) == 4:
            w, x, y, z = args
            self._init_from_values(w, x, y, z)
        else:
            raise ValueError(
                "Function requires either one NumPy array or four quaternion components."
            )

        self._normalize_in_place()

    def _init_from_values(self, w: float, x: float, y: float, z: float):
        self.quaternion = np.quaternion(w, x, y, z)  # type: ignore

    def _init_from_np_array(self, data: npt.NDArray[np.float64]):
        self.quaternion = data

    @staticmethod
    def from_values(
        values: Collection[float], in_frame: Type[InFrame] = Any
    ) -> "Orientation[InFrame]":
        """
        Construct an Orientation from the passed collection of float "values".

        Args:
            values: a four-element tuple, list, numpy array, or other iterable collection. Provided
                values are assumed describe a quaternion and are interpreted in the order
                ``(w, x, y, z)``.
            in_frame: An optional type hint (class type) to constrain the frame of the returned
                Orientation.
        """
        if len(values) != 4:
            raise ValueError(
                "expected quaternion as a four-tuple (w, x, y, z), "
                + f"got object with length {len(values)}"
            )

        return Orientation[InFrame](*values)

    @staticmethod
    def of_identity() -> "Orientation[InFrame]":
        """
        Returns an Orientation representing a null/identity/unit rotation -- "straight ahead".
        """
        return Orientation[InFrame](1, 0, 0, 0)

    def as_tuple(self) -> Tuple[float, float, float, float]:
        """
        Extract the raw values associated with this Orientation's quaternion representation.

        This function should be avoided when possible, as it loses frame-correctness guarantees. If
        possible, perform operations via a Transform such that they retain the associated reference
        frame of involved values.

        Returns:
            The represented quaternion as a tuple of the form ``(w, x, y, z)``.
        """
        return tuple(quaternion.as_float_array(self.quaternion))  # type: ignore

    def as_matrix(self) -> NpArray:
        """
        Returns this Orientation represented as a 3x3 rotation matrix.
        """
        return quaternion.as_rotation_matrix(self.quaternion)  # type: ignore

    def _normalize_in_place(self):
        self.quaternion = np.normalized(self.quaternion)  # type: ignore

    def conjugate(self, in_frame: Type[NewInFrame] = Any) -> "Orientation[NewInFrame]":
        """
        Compute an Orientation representing the reverse rotation.

        The "reverse" orientation describes the orientation of the original reference frame relative
        to the rotated frame that this orientation would describe. For example, if this Orientation
        represents a rotation of positive 45 degrees along the Y axis, the "inverse" would represent
        a rotation of *negative* 45 degrees along the Y axis.

        Applying a rotation and then its reverse is, by design, intended to produce a value
        equivalent to the original.

        Computing the Orientation "reverse" is the quaternion *conjugate*, not the inverse.

        This function is weakly typed with regard to coordinate frames. In theory, the resultant
        value should be interpreted as being in a frame described by the original Orientation's
        rotational transform in its own parent frame. If the original Orientation is the rotational
        component of a rotation-only transform, then the resultant orientation is in the target
        frame of that transform.

        Args:
            in_frame: An optional type hint (class type) to constrain the frame of the returned
                Orientation.

        Returns:
            An Orientation representing the opposite transform of "self".
        """
        return Orientation(self.quaternion.conjugate())

    @staticmethod
    def from_euler_angles(
        roll: float, pitch: float, yaw: float, in_frame: Type[InFrame] = Any
    ) -> "Orientation[InFrame]":
        """
        Converts an euler-angle orientation (in radians) to the equivalent Orientation.

        Rotations are applied in "rotating" frame in the order yaw, pitch, roll. This means that we
        first yaw, then pitch, then roll. The rotations are applied relative to the rotated frame
        at each step.

        Assumes a right-handed coordinate system.

        Args:
            roll: the rotation about the X axis, in radians
            pitch: the rotation about the Y axis, in radians
            yaw: the rotation about the Z axis, in radians

        Returns: An Orientation representing the requested rotation
        """
        quat: NpArray = transforms3d.euler.euler2quat(yaw, pitch, roll, axes="rzyx")
        return Orientation(np.quaternion(*tuple(quat)))  # type: ignore

    @classmethod
    def parse_from_config_primitive(cls, value: PrimitiveConfigType) -> "Orientation[InFrame]":
        """
        Returns an Orientation interpretation of the given human-readable value.

        Expects a three-length list of euler angles, in radians.

        Raises:
            ValueError: if the value is illegal
        """
        values_list = assert_is_list(value, float)

        if len(values_list) != 3:
            raise ValueError(f"Orientation must be a three-element list, got {values_list}")

        roll, pitch, yaw = values_list
        return Orientation.from_euler_angles(roll, pitch, yaw)

    def as_euler_angles(self) -> "EulerOrientation[InFrame]":
        """
        Converts this Orientation into an equivalent EulerOrientation.

        Returns:
            An EulerOrientation representing the euler orientation equivalent of this
            Orientation.
        """
        return EulerOrientation.from_orientation(self)

    @property
    def w(self) -> float:
        """
        Returns the w component of the orientation.
        """
        return self.quaternion.w

    @property
    def x(self) -> float:
        """
        Returns the x component of the orientation.
        """
        return self.quaternion.x

    @property
    def y(self) -> float:
        """
        Returns the y component of the orientation.
        """
        return self.quaternion.y

    @property
    def z(self) -> float:
        """
        Returns the z component of the orientation.
        """
        return self.quaternion.z

    def __eq__(self, other: Any) -> bool:
        """
        Overloads the __eq__ method.

        Checks tuple equality because np.array([1]) == 1.
        """
        if not isinstance(other, self.__class__):
            return NotImplemented
        return self.quaternion == other.quaternion

    def __repr__(self):
        """
        Returns an "instantiation" of the Orientation object in question.
        """
        return str(self)

    def __str__(self):
        """
        Returns an "instantiation" of the Orientation object in question.
        """
        return f"""Orientation(w={self.w}, x={self.x}, y={self.y}, z={self.z})"""


@dataclass
class EulerOrientation(Generic[InFrame]):
    """
    Represents an orientation as an euler angle with roll, pitch, yaw angle components.

    Equivalently, represents a rotation relative to the parent frame.

    Euler angles  are defined as a ``(roll, pitch, yaw)`` tuple.

    Args:
        roll: roll component of the EulerOrientation.
        pitch: pitch component of the EulerOrientation.
        yaw: yaw component of the EulerOrientation.
    """

    roll: float
    pitch: float
    yaw: float

    def __repr__(self):
        """
        Returns an "instantiation" of the EulerOrientation object in question.
        """
        return f"""EulerOrientation({self.roll}, {self.pitch}, {self.yaw})"""

    def __str__(self):
        """
        Returns roll, pitch, and yaw values rounded to the second decimal in a readable format.
        """
        return f"""roll = {self.roll:.2f}; pitch = {self.pitch:.2f}; yaw = {self.yaw:.2f}"""

    def as_tuple(self) -> Tuple[float, float, float]:
        """
        Extract the raw values associated with the EulerOrientation.

        This function should be avoided when possible, as it loses frame-correctness guarantees. If
        possible, perform operations via a Transform such that they retain the associated reference
        frame of involved values.

        Returns:
            The represented euler angle as a tuple of the form ``(roll, pitch, yaw)``.
        """
        return (self.roll, self.pitch, self.yaw)

    @staticmethod
    def from_orientation(orientation: Orientation[InFrame]) -> "EulerOrientation[InFrame]":
        """
        Converts an Orientation to an EulerOrientation (in radians).

        Args:
            orientation: The Orientation we want to convert.

        Returns: An EulerOrientation representing the requested rotation.
        """
        orientation_tuple = orientation.as_tuple()
        euler: tuple[float] = transforms3d.euler.quat2euler(orientation_tuple, axes="rzyx")
        return EulerOrientation(euler[2], euler[1], euler[0])
