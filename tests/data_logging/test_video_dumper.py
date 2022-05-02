import os
from unittest.mock import patch

import numpy as np
import numpy.typing as npt
from dummy_video_dumper import DummyFrameset, DummyTimestamp, DummyVideoDumper

from project_otto.data_logging import VideoDumperConfiguration


def test__video_dumper__write_frames_calls_save_frames():
    with patch.object(DummyVideoDumper, "_dispatch_save_chunk_job") as save_chunk_mocked:
        # Given
        color_arr: npt.NDArray[np.uint8] = np.ones(shape=(3, 3), dtype=np.uint8)
        depth_arr: npt.NDArray[np.uint16] = np.ones(shape=(3, 3), dtype=np.uint16)
        frame = DummyFrameset(color_arr, depth_arr, DummyTimestamp(1), "intrinsics")
        config = VideoDumperConfiguration(30 * 30, 30, 4)
        video_dumper = DummyVideoDumper("testpath", config)

        # When
        for _ in range(2000):
            video_dumper.add_frame(frame)

        # Then
        assert save_chunk_mocked.call_count == 2

        args, _ = save_chunk_mocked.call_args_list[0]
        depth_video_path, color_video_path, color_frames, _, dims, frame_rate = args
        assert depth_video_path == os.path.join("testpath", "0001_depth.avi")
        assert color_video_path == os.path.join("testpath", "0001_color.avi")
        assert dims == (color_arr.shape[1], color_arr.shape[0])
        assert len(color_frames) == 900
        assert frame_rate == 30

        args, _ = save_chunk_mocked.call_args_list[1]
        depth_video_path, color_video_path, color_frames, _, dims, frame_rate = args
        assert depth_video_path == os.path.join("testpath", "0002_depth.avi")
        assert color_video_path == os.path.join("testpath", "0002_color.avi")
        assert dims == (color_arr.shape[1], color_arr.shape[0])
        assert len(color_frames) == 900
        assert frame_rate == 30


def test__video_dumper__names_gracefully_overflow_padding():
    with patch.object(DummyVideoDumper, "_dispatch_save_chunk_job") as save_chunk_mocked:
        # Given
        color_arr: npt.NDArray[np.uint8] = np.ones(shape=(3, 3), dtype=np.uint8)
        depth_arr: npt.NDArray[np.uint16] = np.ones(shape=(3, 3), dtype=np.uint16)
        frame = DummyFrameset(color_arr, depth_arr, DummyTimestamp(1), "intrinsics")
        config = VideoDumperConfiguration(5, 30, 3)
        video_dumper = DummyVideoDumper("testpath", config)

        # When
        max_three_digit_number = 999
        num_frames = max_three_digit_number + 1
        for _ in range(5 * num_frames):
            video_dumper.add_frame(frame)

        # Then
        assert save_chunk_mocked.call_count == num_frames

        args, _ = save_chunk_mocked.call_args_list[-1]
        depth_video_path, color_video_path, _, _, _, _ = args
        assert depth_video_path == os.path.join("testpath", "1000_depth.avi")
        assert color_video_path == os.path.join("testpath", "1000_color.avi")
