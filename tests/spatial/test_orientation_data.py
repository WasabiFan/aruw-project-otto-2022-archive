from typing import Any, Tuple

import numpy as np
import pytest
from numpy.testing import assert_array_almost_equal

from project_otto.spatial import EulerOrientation, Frame, Orientation

PI: float = np.pi
PI_OVER_2: float = np.pi / 2
ROOT_2_OVER_2: float = 0.7071068


class F(Frame):
    """Frame for testing."""

    pass


def test__orientation_init__produces_correct_components_for_already_normed_quaternions():
    # Given
    orientation_0 = Orientation(1, 0, 0, 0, F)
    orientation_1 = Orientation(0.8944272, 0, 0.4472136, 0, F)

    # Then
    assert (
        orientation_0.w == 1
        and orientation_0.x == 0
        and orientation_0.y == 0
        and orientation_0.z == 0
    )
    assert (
        orientation_1.w == pytest.approx(0.8944272)
        and orientation_1.x == 0
        and orientation_1.y == pytest.approx(0.4472136)
        and orientation_1.z == 0
    )


def test__orientation_init__normalizes_non_normed_quaternion():
    # Given
    orientation = Orientation(2, 0, 1, 0, F)

    # When
    normed = orientation.as_tuple()

    # Then
    assert_array_almost_equal(normed, (0.8944272, 0, 0.4472136, 0))


def test__orientation_init__retains_normed_quaternion():
    # Given
    orientation = Orientation(0.8944272, 0, 0.4472136, 0, F)

    # When
    normed = orientation.as_tuple()

    # Then
    assert_array_almost_equal(normed, (0.8944272, 0, 0.4472136, 0))


def test__orientation_eq__equivalent_orientations_are_equal():
    # Given
    orientation_0 = Orientation(4.0, 3.0, 2.0, 1.0, F)
    orientation_1 = Orientation(4, 3, 2, 1, F)
    orientation_2 = Orientation(1, 2, 3, 4, F)

    # Then
    assert orientation_0 == orientation_0
    assert orientation_1 == orientation_1
    assert orientation_2 == orientation_2
    assert orientation_0 == orientation_1
    assert orientation_1 == orientation_0


def test__orientation_eq__distinct_orientations_are_not_equal():
    # Given
    orientation_0 = Orientation(4.0, 3.0, 2.0, 1.0, F)
    orientation_1 = Orientation(4, 3, 2, 1, F)
    orientation_2 = Orientation(1, 2, 3, 4, F)

    # Then
    assert orientation_0 != orientation_2
    assert orientation_2 != orientation_0
    assert orientation_1 != orientation_2
    assert orientation_2 != orientation_1


def test__orientation_repr__orientation_describes_four_named_components():
    # Given
    orientation = Orientation(1, 0, 0, 0, F)

    # Then
    assert repr(orientation) == "Orientation(w=1.0, x=0.0, y=0.0, z=0.0)"


def test__orientation_str__orientation_describes_four_named_components():
    # Given
    orientation = Orientation(1, 0, 0, 0, F)

    # Then
    assert str(orientation) == "Orientation(w=1.0, x=0.0, y=0.0, z=0.0)"


def test__orientation_as_tuple__returns_xyz_tuple():
    # Given
    orientation = Orientation(4.0, 3.0, 2.0, 1.0, F)

    # Then
    assert orientation.as_tuple() == (orientation.w, orientation.x, orientation.y, orientation.z)


def test__orientation_from_values__constructs_equivalent_orientation_from_list():
    # Given
    values = [4.0, 3.0, 2.0, 1.0]

    # When
    orientation = Orientation.from_values(values, F)

    # Then
    assert orientation == Orientation(4.0, 3.0, 2.0, 1.0)


def test__orientation_from_values__constructs_equivalent_orientation_from_np_array():
    # Given
    values: np.ndarray[Any, Any] = np.array([4.0, 3.0, 2.0, 1.0])

    # When
    orientation = Orientation.from_values(values, F)

    # Then
    assert orientation == Orientation(4.0, 3.0, 2.0, 1.0)


def test__orientation_from_values__raises_error_on_improper_length():
    # Given
    values = [4.0, 3.0, 2.0]

    # When
    with pytest.raises(ValueError) as exception:
        _ = Orientation.from_values(values, F)

    # Then
    assert (
        str(exception.value)
        == "expected quaternion as a four-tuple (w, x, y, z), got object with length 3"
    )


def test__orientation_conjugate__returns_reverse_rotation():
    # Given
    # Rotation positive 90 degrees about the X axis
    orientation = Orientation(0.525322, 0.8509035, 0, 0, F)

    #  When
    conjugate = orientation.conjugate(Any)

    # Then
    # Rotation negative 90 degrees about the X axis
    assert_array_almost_equal(conjugate.as_tuple(), (0.525322, -0.8509035, 0, 0))


# TODO: Document where we got these magic numbers.
@pytest.mark.parametrize(
    "roll, pitch, yaw, expected_tuple",
    [
        (PI_OVER_2, 0, 0, (ROOT_2_OVER_2, ROOT_2_OVER_2, 0, 0)),
        (0, PI_OVER_2, 0, (ROOT_2_OVER_2, 0, ROOT_2_OVER_2, 0)),
        (0, 0, PI_OVER_2, (ROOT_2_OVER_2, 0, 0, ROOT_2_OVER_2)),
        (PI_OVER_2, PI_OVER_2, 0, (0.5, 0.5, 0.5, -0.5)),
        (PI_OVER_2, 0, PI_OVER_2, (0.5, 0.5, 0.5, 0.5)),
        (0, PI_OVER_2, PI_OVER_2, (0.5, -0.5, 0.5, 0.5)),
        (PI_OVER_2, PI_OVER_2, PI_OVER_2, (ROOT_2_OVER_2, 0, ROOT_2_OVER_2, 0)),
        (1.0, 2.0, 3.0, (0.4359528, -0.718287, 0.3106225, 0.4444351)),
        (0.23, 0.11, 0.98, (0.8781481, 0.0753912, 0.1021046, 0.4612447)),
        (4.0, 4.0, 4.0, (0.6797594, 0.5015498, -0.1866088, 0.5015498)),
        (0.09, 1.98, 2.46, (0.2186528, -0.7788976, 0.3024117, 0.5040404)),
        (5.09, 0, 0, (-0.8272548, 0.561827, 0, 0)),
        (0, 4.09, 0, (-0.4566301, 0, 0.8896566, 0)),
        (0, 0, 2.46, (0.3342377, 0, 0, 0.9424888)),
    ],
)
def test__orientation_from_euler_angles(
    roll: float, pitch: float, yaw: float, expected_tuple: Tuple[float, float, float, float]
):
    # When
    quaternion = Orientation.from_euler_angles(roll, pitch, yaw)

    # Then
    # Convert the angle to the given quaternion
    assert_array_almost_equal(quaternion.as_tuple(), expected_tuple)


# TODO: Document where we got these magic numbers.
@pytest.mark.parametrize(
    "angle, vector_tuple, expected_tuple",
    [
        (0, (4.56, 0, 0), (1, 0, 0, 0)),
        (0, (0, 1.76, 0), (1, 0, 0, 0)),
        (0, (0, 0, 1.45), (1, 0, 0, 0)),
        (PI, (1, 0, 0), (0, 1, 0, 0)),
        (2, (4.5, 1.2, 0.09), (0.5403023, 0.8129069, 0.2167752, 0.0162581)),
        (0.06, (2.76, 10, 2.4), (0.99955, 0.007775, 0.0281704, 0.0067609)),
        (1.11, (1.11, 1.11, 1.11), (0.8499004, 0.3042309, 0.3042309, 0.30423090)),
        (3.14, (-1.93, -9.87, 1.24), (0.0007963, -0.1904651, -0.9740368, 0.1223714)),
    ],
)
def test__orientation_axangle_to_quat(
    angle: float,
    vector_tuple: Tuple[float, float, float],
    expected_tuple: Tuple[float, float, float, float],
):
    # When
    quaternion = Orientation.from_axis_and_angle(angle, vector_tuple)

    # Then
    # Convert the axis angle to the given quaternion
    assert_array_almost_equal(quaternion.as_tuple(), expected_tuple)


def test__orientation_axangle_to_quat__fails_on_zero_axis():
    # Given
    vector: Tuple[float, float, float] = (0, 0, 0)

    # When
    with pytest.raises(ValueError) as exception:
        _ = Orientation.from_axis_and_angle(1.2, vector)

    # Then
    assert (
        str(exception.value)
        == "Axis-angle form with axis vector (0, 0, 0) "
        + "and angle 1.2 describes undefined orientation"
    )


def test__euler_orientation_repr__returns_correct_string():
    # Given
    euler_orientation = EulerOrientation(1.2345, 0, 0, F)

    # Then
    assert repr(euler_orientation) == "EulerOrientation(1.2345, 0, 0)"


def test__euler_orientation_str__returns_correct_string():
    # Given
    euler_orientation = EulerOrientation(1.2345, 0, 0, F)

    # Then
    assert str(euler_orientation) == "roll = 1.23; pitch = 0.00; yaw = 0.00"


@pytest.mark.parametrize(
    "orientation, expected_tuple",
    [
        (Orientation(ROOT_2_OVER_2, ROOT_2_OVER_2, 0, 0), (PI_OVER_2, 0, 0)),
        (Orientation(ROOT_2_OVER_2, 0, ROOT_2_OVER_2, 0), (0, PI_OVER_2, 0)),
        (Orientation(ROOT_2_OVER_2, 0, 0, ROOT_2_OVER_2), (0, 0, PI_OVER_2)),
        (Orientation(0.5, 0.5, 0.5, -0.5), (PI_OVER_2, PI_OVER_2, 0)),
        (Orientation(0.5, 0.5, 0.5, 0.5), (PI_OVER_2, 0, PI_OVER_2)),
        (Orientation(0.5, -0.5, 0.5, 0.5), (-1.570796, 1.570796, 0)),
        (Orientation(ROOT_2_OVER_2, 0, ROOT_2_OVER_2, 0), (0, PI_OVER_2, 0)),
        (Orientation(0.4359528, -0.718287, 0.3106225, 0.4444351), (-2.141593, 1.141593, -0.141593)),
        (Orientation(0.8781481, 0.0753912, 0.1021046, 0.4612447), (0.23, 0.11, 0.98)),
        (Orientation(0.6797594, 0.5015498, -0.1866088, 0.5015498), (0.858407, -0.858407, 0.858407)),
        (
            Orientation(0.2186528, -0.7788976, 0.3024117, 0.5040404),
            (-3.051592, 1.161593, -0.681592),
        ),
        (Orientation(-0.8272548, 0.561827, 0, 0), (-1.193185, 0, 0)),
        (Orientation(-0.4566301, 0, 0.8896566, 0), (3.141593, -0.948407, 3.141593)),
        (Orientation(0.3342377, 0, 0, 0.9424888), (0, 0, 2.46)),
    ],
)
def test__euler_orientation_from_orientation(
    orientation: Orientation[F], expected_tuple: Tuple[float, float, float]
):
    euler = EulerOrientation.from_orientation(orientation)

    assert_array_almost_equal(euler.as_tuple(), expected_tuple)
