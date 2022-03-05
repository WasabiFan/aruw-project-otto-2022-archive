from typing import List

from project_otto.time import Duration
from project_otto.update_rate_monitor import UpdateRateMonitor


def _mock_perf_counter_returning(next_results: List[int]):
    return lambda: next_results.pop(0)


def test__update_rate_monitor__updates_since_reset_initially_zero():
    # Given
    monitor = UpdateRateMonitor(_mock_perf_counter_returning([0]))

    # When
    updates_since_reset = monitor.updates_since_reset

    # Then
    assert updates_since_reset == 0


def test__update_rate_monitor__duration_since_reset_initially_zero():
    # Given
    monitor = UpdateRateMonitor(_mock_perf_counter_returning([0]))

    # When
    duration_since_reset = monitor.duration_since_reset

    # Then
    assert duration_since_reset == Duration(0)


def test__update_rate_monitor__average_period_initially_none():
    # Given
    monitor = UpdateRateMonitor(_mock_perf_counter_returning([0]))

    # When
    average_update_period = monitor.average_update_period

    # Then
    assert average_update_period is None


def test__update_rate_monitor__single_update_gives_its_own_duration_as_average_period():
    # Given
    monitor = UpdateRateMonitor(_mock_perf_counter_returning([100, 200]))

    # When
    monitor.register_update_complete()

    # Then
    assert monitor.updates_since_reset == 1
    assert monitor.duration_since_reset == Duration(100)
    assert monitor.average_update_period == Duration(100)


def test__update_rate_monitor__two_updates_average_duration():
    # Given
    monitor = UpdateRateMonitor(_mock_perf_counter_returning([100, 200, 400]))

    # When
    monitor.register_update_complete()
    monitor.register_update_complete()

    # Then
    assert monitor.updates_since_reset == 2
    assert monitor.duration_since_reset == Duration(300)
    assert monitor.average_update_period == Duration(150)


def test__update_rate_monitor__three_updates_average_duration():
    # Given
    monitor = UpdateRateMonitor(_mock_perf_counter_returning([100, 200, 400, 700]))

    # When
    monitor.register_update_complete()
    monitor.register_update_complete()
    monitor.register_update_complete()

    # Then
    assert monitor.updates_since_reset == 3
    assert monitor.duration_since_reset == Duration(600)
    assert monitor.average_update_period == Duration(200)


def test__update_rate_monitor__reset_resets_all_state():
    # Given
    monitor = UpdateRateMonitor(_mock_perf_counter_returning([100, 200, 300, 400]))
    monitor.register_update_complete()
    monitor.register_update_complete()

    # When
    monitor.reset()

    # Then
    assert monitor.updates_since_reset == 0
    assert monitor.duration_since_reset == Duration(0)
    assert monitor.average_update_period is None
