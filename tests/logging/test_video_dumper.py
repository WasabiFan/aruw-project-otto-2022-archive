import os
from unittest.mock import patch

import numpy as np
import numpy.typing as npt
from dummy_video_dumper import DummyVideoDumper

from project_otto.logging import VideoDumperConfiguration
from project_otto.time import Timestamp
from tests.logging.dummy_video_dumper import DummyFrameset


# Timestamp types for testing
class T(Timestamp["T"]):
    pass


def test__video_dumper__write_frames_calls_save_frames():
    with patch.object(DummyVideoDumper, "_dispatch_save_chunk_job") as save_chunk_mocked:
        # Given
        color_arr: npt.NDArray[np.uint8] = np.ones(shape=(3, 3), dtype=np.uint8)
        depth_arr: npt.NDArray[np.uint16] = np.ones(shape=(3, 3), dtype=np.uint16)
        frame = DummyFrameset(color_arr, depth_arr, T(1), "intrinsics")
        config: VideoDumperConfiguration = VideoDumperConfiguration(30 * 30, 30, "testpath")
        video_dumper = DummyVideoDumper(config)

        # When
        for _ in range(2000):
            video_dumper.add_frame(frame)

        # Then
        assert save_chunk_mocked.call_count == 2

        args, _ = save_chunk_mocked.call_args_list[0]
        depth_video_path, color_video_path, color_frames, _, dims, frame_rate = args
        assert depth_video_path == os.path.join("testpath", "0_depth.avi")
        assert color_video_path == os.path.join("testpath", "0_color.avi")
        assert dims == (color_arr.shape[1], color_arr.shape[0])
        assert len(color_frames) == 900
        assert frame_rate == 30

        args, _ = save_chunk_mocked.call_args_list[1]
        depth_video_path, color_video_path, color_frames, _, dims, frame_rate = args
        assert depth_video_path == os.path.join("testpath", "1_depth.avi")
        assert color_video_path == os.path.join("testpath", "1_color.avi")
        assert dims == (color_arr.shape[1], color_arr.shape[0])
        assert len(color_frames) == 900
        assert frame_rate == 30
