import pytest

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
def test__complex_duration_math__returns_correct_timestamp(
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


@ui_test
def test__timestamp_plus_duration__returns_correct_timestamp(
    typecheck_snapshot: TypecheckSnapshotFixture,
):
    typecheck_snapshot.assert_passing_typecheck(
        """
        from typing import TypeVar
        from project_otto.time import Timestamp, TimeDomain, Duration

        TimestampType = TypeVar("TimestampType", bound=Timestamp[TimeDomain])

        def foo(a: TimestampType) -> TimestampType:
            b = a + Duration(5)

            reveal_type(b)

            return b
        """
    )


@ui_test
def test__timestamp_minus_duration__returns_correct_timestamp(
    typecheck_snapshot: TypecheckSnapshotFixture,
):
    typecheck_snapshot.assert_passing_typecheck(
        """
        from typing import TypeVar
        from project_otto.time import Timestamp, TimeDomain, Duration

        TimestampType = TypeVar("TimestampType", bound=Timestamp[TimeDomain])

        def foo(a: TimestampType) -> TimestampType:
            b = a - Duration(5)

            reveal_type(b)

            return b
        """
    )


@ui_test
def test__timestamp_comparisons__comparisons_to_same_type_pass_typecheck(
    typecheck_snapshot: TypecheckSnapshotFixture,
):
    typecheck_snapshot.assert_passing_typecheck(
        """
        from project_otto.time import Timestamp, TimeDomain

        class TDA(TimeDomain):
            pass

        class A(Timestamp[TDA]):
            pass

        a1 = A(123)
        a2 = A(456)

        _ = a1 > a2
        _ = a1 < a2
        _ = a1 >= a2
        _ = a1 <= a2
        _ = a1 == a2
        """
    )


@ui_test
@pytest.mark.parametrize(
    ("operator", "operator_name"),
    [(">", "gt"), ("<", "lt"), (">=", "ge"), ("<=", "le")],
)
def test__timestamp_comparisons__comparisons_to_different_type_fail_typecheck(
    typecheck_snapshot: TypecheckSnapshotFixture,
    operator: str,
    # Dummy name parameter to differentiate snapshot folders on disk
    operator_name: str,
):
    typecheck_snapshot.assert_failing_typecheck(
        f"""
        from project_otto.time import Timestamp, TimeDomain

        class TDA(TimeDomain):
            pass

        class A(Timestamp[TDA]):
            pass

        class TDB(TimeDomain):
            pass

        class B(Timestamp[TDB]):
            pass

        a = A(123)
        b = B(456)

        reveal_type(a)
        reveal_type(b)
        _ = a {operator} b
        """
    )


@ui_test
@pytest.mark.skip(
    """
    Our current type structure fails to prevent comparisons between differing generic types. This
    may be considered a Pyright bug, but it's unclear.
    """
)
@pytest.mark.parametrize(
    ("operator", "operator_name"),
    [(">", "gt"), ("<", "lt"), (">=", "ge"), ("<=", "le")],
)
def test__timestamp_comparisons__comparisons_to_different_generic_typevar_fail_typecheck(
    typecheck_snapshot: TypecheckSnapshotFixture,
    operator: str,
    # Dummy name parameter to differentiate snapshot folders on disk
    operator_name: str,
):
    typecheck_snapshot.assert_failing_typecheck(
        f"""
        from typing import TypeVar
        from project_otto.time import Timestamp, TimeDomain

        TimestampTypeA = TypeVar("TimestampTypeA", bound=Timestamp[TimeDomain])
        TimestampTypeB = TypeVar("TimestampTypeB", bound=Timestamp[TimeDomain])

        def compare(
            a: TimestampTypeA,
            b: TimestampTypeB,
            _x: TimestampTypeA,
            _y: TimestampTypeB,
        ) -> bool:
            return a {operator} b
        """
    )
