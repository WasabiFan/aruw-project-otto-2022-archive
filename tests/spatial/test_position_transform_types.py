from tests._test_utils.typechecker_ui_testing import TypecheckSnapshotFixture, ui_test


@ui_test
def test__apply_to_position__matching_input_frames_are_compatible(
    typecheck_snapshot: TypecheckSnapshotFixture,
):
    typecheck_snapshot.assert_passing_typecheck(
        """
        from project_otto.spatial import Position, Transform, Frame

        class F1(Frame):
            pass

        class F2(Frame):
            pass

        def func(
            point: Position[F1], transform: Transform[F1, F2]
        ):
            _ = transform.apply_to_position(point)
        """
    )


@ui_test
def test__apply_to_position__transform_result_is_compatible_with_output_frame(
    typecheck_snapshot: TypecheckSnapshotFixture,
):
    typecheck_snapshot.assert_passing_typecheck(
        """
        from project_otto.spatial import Position, Transform, Frame

        class F1(Frame):
            pass

        class F2(Frame):
            pass

        def func(
            point: Position[F1], transform: Transform[F1, F2]
        ) -> Position[F2]:
            return transform.apply_to_position(point)
        """
    )


@ui_test
def test__apply_to_position__differing_input_frames_fail_typecheck(
    typecheck_snapshot: TypecheckSnapshotFixture,
):
    typecheck_snapshot.assert_failing_typecheck(
        """
        from project_otto.spatial import Position, Transform, Frame

        class F1(Frame):
            pass

        class F2(Frame):
            pass

        def func(
            point: Position[F1], transform: Transform[F2, F1]
        ):
            _ = transform.apply_to_position(point)
        """
    )


@ui_test
def test__apply_to_position__differing_output_frames_fail_typecheck(
    typecheck_snapshot: TypecheckSnapshotFixture,
):
    typecheck_snapshot.assert_failing_typecheck(
        """
        from project_otto.spatial import Position, Transform, Frame

        class F1(Frame):
            pass

        class F2(Frame):
            pass

        class F3(Frame):
            pass

        def func(
            point: Position[F1], transform: Transform[F1, F2]
        ) -> Position[F3]:
            return transform.apply_to_position(point)
        """
    )
