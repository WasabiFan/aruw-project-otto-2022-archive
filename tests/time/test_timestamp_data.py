from project_otto.time import Duration, TimeDomain, Timestamp


# Time Domains for testing
class TestDomain1(TimeDomain):
    pass


class TestDomain2(TimeDomain):
    pass


# Timestamps for testing
class T1(Timestamp[TestDomain1]):
    pass


class T2(Timestamp[TestDomain2]):
    pass


def test__eq__returns_equal_unequal_correctly():
    # Given
    t1_0 = T1(1)
    t1_1 = T1(1)
    t1_2 = T1(2)

    # Then
    assert t1_0 == t1_1 and t1_0 != t1_2


def test__eq__returns_false_for_differing_types():
    # Given
    t1 = T1(1)
    t2 = T2(1)

    # Then
    assert not t1 == t2


def test__init__correct_values_stored():
    # Given
    t1_0 = T1(5)
    t2_0 = T2(-50)
    t2_1 = T2(0)

    # Then
    assert t1_0.time_microsecs == 5 and t2_0.time_microsecs == -50 and t2_1.time_microsecs == 0


def test_arithmetic_duration_operations_correct_timestamps_created():
    # Given
    t1_0 = T1(10)
    t1_1 = T1(20)
    t1_2 = T1(5)

    # When
    t1_3 = t1_0 + Duration(10)
    t1_4 = t1_2 - Duration(10)
    t1_5 = t1_0 - Duration(5)

    # Then
    assert t1_3 == t1_1 and t1_4 == T1(-5) and t1_5 == t1_2


def test_subtracting_timestamps_correct_durations_created():
    # Given
    t1_0 = T1(15)
    t1_1 = T1(10)
    t1_2 = T1(5)
    dur_0 = Duration(5)
    dur_1 = Duration(-5)

    # When
    dur_2 = t1_0 - t1_1
    dur_3 = t1_1 - t1_0
    dur_4 = t1_1 - t1_2

    # Then
    assert dur_2 == dur_0 and dur_3 == dur_1 and dur_4 == dur_0


def test_comparison_operators_compare_correctly():
    # Given
    t1_0 = T1(10)
    t1_1 = T1(15)
    t1_2 = T1(10)
    # Then
    assert (
        t1_0 < t1_1
        and t1_1 > t1_0
        and t1_0 <= t1_1
        and t1_1 >= t1_0
        and t1_0 <= t1_2
        and t1_0 >= t1_2
    )


def test__str__correct_representation():
    # Given
    t1_0 = T1(10)
    t1_1 = T2(15)
    # Then
    assert str(t1_0) == "10 us" and str(t1_1) == "15 us"
