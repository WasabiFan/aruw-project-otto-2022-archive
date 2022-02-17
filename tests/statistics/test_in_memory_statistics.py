from pytest import approx

from project_otto.logging.statistics import InMemoryStatisticsStore, StatisticsStore


def test__statistics_register_new_counter_statistic__new_counter_statistic_registered():
    # Given
    in_memory_statistic: StatisticsStore = InMemoryStatisticsStore()

    # When
    new_counter_statistic = in_memory_statistic.register_new_counter_statistic("testInt")

    # Then
    assert (
        new_counter_statistic.get_name() == "testInt"
        and in_memory_statistic.get_int("testInt") == 0
    )


def test__statistics_register_new_float_statistic__new_float_statistic_registered():
    # Given
    in_memory_statistic: StatisticsStore = InMemoryStatisticsStore()

    # When
    new_float_statistic = in_memory_statistic.register_new_float_statistic("testFloat")

    # Then
    assert new_float_statistic.get_name() == "testFloat" and in_memory_statistic.get_float(
        "testFloat"
    ) == approx(0.0)


def test__counter_statistic__add_reflected_in_get():
    # Given
    in_memory_statistic: StatisticsStore = InMemoryStatisticsStore()
    new_counter_statistic = in_memory_statistic.register_new_counter_statistic("testInt")

    # When
    new_counter_statistic.add(5)

    # Then
    assert in_memory_statistic.get_int("testInt") == 5


def test__float_statistic__add_reflected_in_get():
    # Given
    in_memory_statistic: StatisticsStore = InMemoryStatisticsStore()
    new_float_statistic = in_memory_statistic.register_new_float_statistic("testFloat")

    # When
    new_float_statistic.add(5.0)

    # Then
    assert in_memory_statistic.get_float("testFloat") == approx(5.0)


def test__counter_statistic__subtract_reflected_in_get():
    # Given
    in_memory_statistic: StatisticsStore = InMemoryStatisticsStore()
    new_counter_statistic = in_memory_statistic.register_new_counter_statistic("testInt")

    # When
    new_counter_statistic.subtract(5)

    # Then
    assert in_memory_statistic.get_int("testInt") == -5


def test__float_statistic__subtract_reflected_in_get():
    # Given
    in_memory_statistic: StatisticsStore = InMemoryStatisticsStore()
    new_float_statistic = in_memory_statistic.register_new_float_statistic("testFloat")

    # When
    new_float_statistic.subtract(5.0)

    # Then
    assert in_memory_statistic.get_float("testFloat") == approx(-5.0)
