import logging
import os
from dataclasses import dataclass
from unittest.mock import patch

import numpy as np
import numpy.typing as npt
from dummy_video_dumper import DummyFrameset, DummyTimestamp, DummyVideoDumper
from pytest import LogCaptureFixture

from project_otto.data_logging import (
    SpaceAwareDiskVideoDumper,
    SpaceAwareDiskVideoDumperConfiguration,
    VideoDumperConfiguration,
)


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


def test__space_aware_disk_video_dumper__dump_video_when_disk_is_not_full(
    caplog: LogCaptureFixture,
):
    with patch.object(
        SpaceAwareDiskVideoDumper.__base__, "_dispatch_save_chunk_job"
    ) as _dispatch_save_chuck_mocked:
        with patch.object(os, "statvfs", return_value=DummyDiskStat(1001, 1024)):

            # Given
            color_arr: npt.NDArray[np.uint8] = np.ones(shape=(3, 3), dtype=np.uint8)
            depth_arr: npt.NDArray[np.uint16] = np.ones(shape=(3, 3), dtype=np.uint16)
            frame = DummyFrameset(color_arr, depth_arr, DummyTimestamp(1), "intrinsics")
            config = SpaceAwareDiskVideoDumperConfiguration(30 * 30, 30, 3, 1000)
            video_dumper = SpaceAwareDiskVideoDumper[DummyFrameset]("testpath", config)

            # When
            for _ in range(1800):
                video_dumper.add_frame(frame)

            # Then
            assert _dispatch_save_chuck_mocked.call_count == 2
            assert caplog.record_tuples == []


def test__space_aware_disk_video_dumper__degrade_when_disk_is_full(caplog: LogCaptureFixture):
    with patch.object(
        SpaceAwareDiskVideoDumper.__base__, "_dispatch_save_chunk_job"
    ) as _dispatch_save_chunk_mocked:
        with patch.object(os, "statvfs", return_value=DummyDiskStat(1000, 1024)):
            color_arr: npt.NDArray[np.uint8] = np.ones(shape=(3, 3), dtype=np.uint8)
            depth_arr: npt.NDArray[np.uint16] = np.ones(shape=(3, 3), dtype=np.uint16)
            frame = DummyFrameset(color_arr, depth_arr, DummyTimestamp(1), "intrinsics")
            config = SpaceAwareDiskVideoDumperConfiguration(30 * 30, 30, 3, 10000)
            video_dumper = SpaceAwareDiskVideoDumper[DummyFrameset]("testpath", config)

            # When
            for _ in range(1800):
                video_dumper.add_frame(frame)

            # Then
            assert _dispatch_save_chunk_mocked.call_count == 0
            assert caplog.record_tuples == [
                (
                    "root",
                    logging.WARNING,
                    "Stopped dumping video: 1."
                    + " Disk does not have enough space."
                    + " The current disk space is 1000 kbyte.",
                ),
                (
                    "root",
                    logging.WARNING,
                    "Stopped dumping video: 2."
                    + " Disk does not have enough space."
                    + " The current disk space is 1000 kbyte.",
                ),
            ]


@dataclass
class DummyDiskStat:
    f_bavail: int
    f_frsize: int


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
