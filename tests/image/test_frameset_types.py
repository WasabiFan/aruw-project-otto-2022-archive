from tests._test_utils.typechecker_ui_testing import TypecheckSnapshotFixture, ui_test


@ui_test
def test__framesets_do_not_accept_invalid_timestamps(
    typecheck_snapshot: TypecheckSnapshotFixture,
):
    typecheck_snapshot.assert_failing_typecheck(
        """
        import numpy as np
        import numpy.typing as npt

        from typing import Any

        from project_otto.geometry import Point
        from project_otto.image import Frameset
        from project_otto.spatial import Position
        from project_otto.time import Timestamp, TimeDomain


        class TDA(TimeDomain):
            pass

        class TDB(TimeDomain):
            pass

        class T1(Timestamp[TDA]):
            pass

        class T2(Timestamp[TDB]):
            pass


        class FS1(Frameset[Any, T1]):
            def position_to_point(self, pos: Position[Any]) -> Point[Any]:
                return Point(1, 1)

            def point_to_position(self, pt: Point[Any], depth: float) -> Position[Any]:
                return Position(1, 1, 1)

        color_arr: npt.NDArray[np.uint8] = np.ones(shape=(3, 3), dtype=np.uint8)
        depth_arr: npt.NDArray[np.uint16] = np.ones(shape=(3, 3), dtype=np.uint16)
        _ = FS1(color_arr, depth_arr, T2(1), "intrinsics")
        """
    )
