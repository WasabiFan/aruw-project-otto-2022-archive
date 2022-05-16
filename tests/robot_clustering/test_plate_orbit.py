import numpy as np

from project_otto.robot_clustering import ObserverState, PlateOrbit, PlateOrbitBuilder
from project_otto.spatial import Frame, Position, Vector


class F(Frame):
    """Frame for testing."""

    pass


def test__init__gives_correct_plate_orbit():
    # Given
    center = Position[F](2.0, 2.0, 2.0)
    radius = 0.5
    orbit = PlateOrbit(center=center, radius=radius)

    # Then
    assert orbit.center == center and orbit.radius == radius


def test__from_one_plate__gives_correct_plate_orbit():
    # Given
    observer = ObserverState(Position[F].of_origin())
    radius_prior = 0.3

    builder = PlateOrbitBuilder(observer, radius_prior)
    observed_plate = Position[F].from_values([1.0, 1.0, 1.0])
    predicted_orbit = builder.from_one_plate(observed_plate)

    # Then
    expected_center = observed_plate + radius_prior * Vector[F].from_values([1.0, 1.0, 0.0]).unit()
    expected_orbit = PlateOrbit(expected_center, radius_prior)

    assert predicted_orbit == expected_orbit


def test__from_two_plates__gives_correct_plate_orbit():
    # Given
    observer = ObserverState(Position[F].of_origin())
    radius_prior = 0.3

    builder = PlateOrbitBuilder(observer, radius_prior)
    observed_a_plate = Position[F].from_values([0.0, 1.0, 1.0])
    observed_b_plate = Position[F].from_values([1.0, 0.0, 1.0])

    predicted_orbit = builder.from_two_plates(observed_a_plate, observed_b_plate)

    # Then
    expected_center = Position[F].from_values([1.0, 1.0, 1.0])
    expected_orbit = PlateOrbit(expected_center, radius=1.0)
    assert predicted_orbit == expected_orbit


def test__nearest__gives_correct_position_outside_plate_orbit():
    # Given
    point = Position[F](1.0, 1.0, 1.0)
    center = Position[F](2.0, 2.0, 2.0)
    radius = 0.5
    orbit = PlateOrbit(center=center, radius=radius)

    # Then
    expected = center + radius * Vector.from_values([-1.0, -1.0, 0.0]).unit()
    assert np.allclose(orbit.nearest(point).as_tuple(), expected.as_tuple())


def test__nearest__gives_correct_position_inside_plate_orbit():
    # Given
    point = Position[F](3.0, 3.0, -1.0)
    center = Position[F](2.0, 2.0, 2.0)
    radius = 4.0
    orbit = PlateOrbit(center=center, radius=radius)

    # Then
    expected = center + radius * Vector.from_values([1.0, 1.0, 0.0]).unit()
    assert np.allclose(orbit.nearest(point).as_tuple(), expected.as_tuple())
