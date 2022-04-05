from tests._test_utils.typechecker_ui_testing import TypecheckSnapshotFixture, ui_test


@ui_test
def test__assignment__matching_timestamps_are_type_compatible(
    typecheck_snapshot: TypecheckSnapshotFixture,
):
    typecheck_snapshot.assert_passing_typecheck(
        """
        from project_otto.time import Timestamp, TimeDomain

        class TD(TimeDomain):
            pass

        class T(Timestamp[TD]):
            pass

        def func(time: T) -> T:
            return time
        """
    )


@ui_test
def test__assignment__differing_timestamps_class_types_are_incompatible(
    typecheck_snapshot: TypecheckSnapshotFixture,
):
    typecheck_snapshot.assert_failing_typecheck(
        """
        from project_otto.time import Timestamp, TimeDomain

        class TDA(TimeDomain):
            pass

        class TDB(TimeDomain):
            pass

        class A(Timestamp[TDA]):
            pass

        class B(Timestamp[TDB]):
            pass

        def func(time: A) -> B:
            return time
        """
    )


@ui_test
def test__init__unknown_generic_in_variable_fails_typecheck(
    typecheck_snapshot: TypecheckSnapshotFixture,
):
    """Our Pyright config should disallow variables with unknown types."""
    typecheck_snapshot.assert_failing_typecheck(
        """
        from project_otto.time import Timestamp
        val = Timestamp(5)
        """
    )


@ui_test
def test__arithmetic_operator__differing_timestamps_trigger_typecheck(
    typecheck_snapshot: TypecheckSnapshotFixture,
):
    typecheck_snapshot.assert_failing_typecheck(
        """
        from project_otto.time import Duration, Timestamp, TimeDomain

        class TDA(TimeDomain):
            pass

        class TDB(TimeDomain):
            pass

        class A(Timestamp[TDA]):
            pass

        class B(Timestamp[TDB]):
            pass

        def func() -> Duration:
            a = A(5)
            b = B(2)
            return a - b
        """
    )


@ui_test
def test__comparison_operator__differing_timestamps_trigger_typecheck(
    typecheck_snapshot: TypecheckSnapshotFixture,
):
    typecheck_snapshot.assert_failing_typecheck(
        """
        from project_otto.time import Timestamp, TimeDomain

        class TDA(TimeDomain):
            pass

        class TDB(TimeDomain):
            pass

        class A(Timestamp[TDA]):
            pass

        class B(Timestamp[TDB]):
            pass

        def func() -> bool:
            a = A(5)
            b = B(2)
            if a > b:
                return True
            return False
        """
    )


@ui_test
def test__timestamp_plus_duration__returns_timestamp(
    typecheck_snapshot: TypecheckSnapshotFixture,
):
    typecheck_snapshot.assert_passing_typecheck(
        """
        from project_otto.time import Timestamp, TimeDomain

        class TDA(TimeDomain):
            pass

        class A(Timestamp[TDA]):
            pass


        def func() -> Timestamp[TDA]:
            a = A(5)
            b = A(4)
            c = A(10)
            d = a + (c-b)
            reveal_type(d)
            return d
        """
    )
