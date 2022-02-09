from numpy.testing import assert_array_almost_equal

from project_otto.frames import WorldFrame
from project_otto.robot_tracking import PositionMovingAverage
from project_otto.spatial import Position


def test__initial_mean__correct_mean():
    # Given
    max_window_length: int = 3
    position: Position[WorldFrame] = Position(1.0, 2.0, 3.0)
    moving_average: PositionMovingAverage[WorldFrame] = PositionMovingAverage(
        initial_estimate=position, max_window_length=max_window_length
    )

    # Then
    assert_array_almost_equal(moving_average.mean.as_tuple(), (1.0, 2.0, 3.0))


def test__window_max_length__correct_value():
    # Given
    max_window_length: int = 3
    position: Position[WorldFrame] = Position(1.0, 2.0, 3.0)
    moving_average: PositionMovingAverage[WorldFrame] = PositionMovingAverage(
        initial_estimate=position, max_window_length=max_window_length
    )

    # Then
    assert moving_average.max_window_length == max_window_length


def test__incremental_mean__less_than_window_size_updates_correct_mean_0():
    # Given
    max_window_length: int = 4
    position: Position[WorldFrame] = Position(1.0, 2.0, 3.0)
    moving_average: PositionMovingAverage[WorldFrame] = PositionMovingAverage(
        initial_estimate=position, max_window_length=max_window_length
    )
    moving_average.update(Position(3.0, 2.0, 1.0))
    moving_average.update(Position(2.0, 2.0, 2.0))

    # Then
    assert_array_almost_equal(moving_average.mean.as_tuple(), (2.0, 2.0, 2.0))


def test__incremental_mean__less_than_window_size_updates_correct_mean_1():
    # Given
    max_window_length: int = 5
    position: Position[WorldFrame] = Position(1.0, 2.0, 3.0)
    moving_average: PositionMovingAverage[WorldFrame] = PositionMovingAverage(
        initial_estimate=position, max_window_length=max_window_length
    )
    moving_average.update(Position(3.0, 2.0, 1.0))
    moving_average.update(Position(0.0, 0.0, 0.0))
    moving_average.update(Position(4.0, 4.0, 4.0))
    moving_average.update(Position(2.0, 2.0, 2.0))

    # Then
    assert_array_almost_equal(moving_average.mean.as_tuple(), (2.0, 2.0, 2.0))


def test__incremental_mean__greater_than_window_size_updates_correct_mean_1():
    # Given
    max_window_length: int = 2
    position: Position[WorldFrame] = Position(1.0, 2.0, 3.0)
    moving_average: PositionMovingAverage[WorldFrame] = PositionMovingAverage(
        initial_estimate=position, max_window_length=max_window_length
    )
    moving_average.update(Position(3.0, 2.0, 1.0))
    moving_average.update(Position(0.0, 0.0, 0.0))
    moving_average.update(Position(4.0, 4.0, 1.0))
    moving_average.update(Position(4.0, 2.0, 2.0))

    # Then
    assert_array_almost_equal(moving_average.mean.as_tuple(), (4.0, 3.0, 1.5))


def test__incremental_mean__greater_than_window_size_updates_correct_mean_2():
    # Given
    max_window_length: int = 1
    position: Position[WorldFrame] = Position(1.0, 2.0, 3.0)
    moving_average: PositionMovingAverage[WorldFrame] = PositionMovingAverage(
        initial_estimate=position, max_window_length=max_window_length
    )
    moving_average.update(Position(3.0, 2.0, 1.0))
    moving_average.update(Position(0.0, 0.0, 0.0))
    moving_average.update(Position(4.0, 4.0, 1.0))
    moving_average.update(Position(4.0, 2.0, 2.0))

    # Then
    assert_array_almost_equal(moving_average.mean.as_tuple(), (4.0, 2.0, 2.0))


def test__incremental_mean__greater_than_window_size_updates_correct_mean_3():
    # Given
    max_window_length: int = 3
    position: Position[WorldFrame] = Position(1.0, 2.0, 3.0)
    moving_average: PositionMovingAverage[WorldFrame] = PositionMovingAverage(
        initial_estimate=position, max_window_length=max_window_length
    )
    moving_average.update(Position(3.0, 2.0, 1.0))
    moving_average.update(Position(0.0, 0.0, 0.0))
    moving_average.update(Position(4.0, 4.0, 1.0))
    moving_average.update(Position(5.0, 2.0, 2.0))

    # Then
    assert_array_almost_equal(moving_average.mean.as_tuple(), (3.0, 2.0, 1.0))


def test__age__correct_value_0():
    # Given
    max_window_length: int = 3
    position: Position[WorldFrame] = Position(1.0, 2.0, 3.0)
    moving_average: PositionMovingAverage[WorldFrame] = PositionMovingAverage(
        initial_estimate=position, max_window_length=max_window_length
    )

    # Then
    assert moving_average.age == 0


def test__age__correct_value_1():
    # Given
    max_window_length: int = 3
    position: Position[WorldFrame] = Position(1.0, 2.0, 3.0)
    moving_average: PositionMovingAverage[WorldFrame] = PositionMovingAverage(
        initial_estimate=position, max_window_length=max_window_length
    )

    moving_average.update()
    moving_average.update()
    moving_average.update()

    # Then
    assert moving_average.age == 3
