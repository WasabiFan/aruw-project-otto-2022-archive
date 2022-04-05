import abc
from typing import Any, List, Tuple

import numpy as np
import numpy.typing as npt

from project_otto.data_logging import VideoDumper
from project_otto.geometry import Point
from project_otto.image import Frameset
from project_otto.spatial import Frame, Position
from project_otto.time import TimeDomain, Timestamp


# Frame types for testing
class DummyFrame(Frame):
    """
    Dummy frame for dummy video dumper.
    """

    pass


# Timestamp types for testing
class DummyTD(TimeDomain):
    pass


class DummyTimestamp(Timestamp[DummyTD]):
    """
    Dummy timestamp for dummy video dumper.
    """

    pass


# Frameset implementations for testing
class DummyFrameset(Frameset[DummyFrame, DummyTimestamp], metaclass=abc.ABCMeta):
    """
    Dummy frameset for dummy video dumper.
    """

    def position_to_point(self, pos: Position[DummyFrame]) -> Point[Any]:
        """
        Stub.
        """
        return Point(0, 0)

    def point_to_position(self, pt: Point[Any], depth: float) -> Position[DummyFrame]:
        """
        Stub.
        """
        return Position[DummyFrame](0, 0, 0)


class DummyVideoDumper(VideoDumper[DummyFrameset]):
    """
    Dummy video dumper is a placeholder for Video Dumper for unit testing.

    Dummy Video Dumper can be used during unit testing to prevent a module from actually saving
    frames to disk.
    """

    def _dispatch_save_chunk_job(
        self,
        depth_video_path: str,
        color_video_path: str,
        color_frames: List[npt.NDArray[np.uint8]],
        depth_frames: List[npt.NDArray[np.uint16]],
        dims: Tuple[int, int],
        frame_rate: int,
    ):
        """
        Stub for saving frames to a video chunk.
        """
        pass
