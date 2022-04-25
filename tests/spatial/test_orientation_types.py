from tests._test_utils.typechecker_ui_testing import TypecheckSnapshotFixture, ui_test


@ui_test
def test__assignment__matching_frames_are_type_compatible(
    typecheck_snapshot: TypecheckSnapshotFixture,
):
    typecheck_snapshot.assert_passing_typecheck(
        """
        from project_otto.spatial import Orientation, Frame

        class F(Frame):
            pass

        def func(point: Orientation[F]) -> Orientation[F]:
            return point
        """
    )


@ui_test
def test__assignment__differing_frames_trigger_typecheck_error(
    typecheck_snapshot: TypecheckSnapshotFixture,
):
    typecheck_snapshot.assert_failing_typecheck(
        """
        from project_otto.spatial import Orientation, Frame

        class F1(Frame):
            pass

        class F2(Frame):
            pass

        def func(point: Orientation[F1]) -> Orientation[F2]:
            return point
        """
    )


@ui_test
def test__init__infers_selected_frame(typecheck_snapshot: TypecheckSnapshotFixture):
    typecheck_snapshot.assert_passing_typecheck(
        """
        from project_otto.spatial import Orientation, Frame

        class F(Frame):
            pass

        _ = reveal_type(Orientation[F](1, 2, 3, 4))
        """
    )


@ui_test
def test__init__unknown_generic_in_variable_fails_typecheck(
    typecheck_snapshot: TypecheckSnapshotFixture,
):
    """Our Pyright config should disallow variables with unknown types."""
    typecheck_snapshot.assert_failing_typecheck(
        """
        from project_otto.spatial import Orientation
        val = Orientation(1, 2, 3, 4)
        """
    )


@ui_test
def test__from_values__infers_selected_frame(typecheck_snapshot: TypecheckSnapshotFixture):
    typecheck_snapshot.assert_passing_typecheck(
        """
        from project_otto.spatial import Orientation, Frame

        class F(Frame):
            pass

        _ = reveal_type(Orientation.from_values((1, 2, 3, 4), F))
        """
    )
