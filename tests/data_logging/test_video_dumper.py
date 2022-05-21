import os
from dataclasses import dataclass

import numpy as np
import numpy.typing as npt
import pytest
from dummy_video_dumper import DummyFrameset, DummyTimestamp, DummyVideoDumper
from pytest import LogCaptureFixture

from project_otto.data_logging import VideoDumperConfiguration


def test__video_dumper__video_paths():
    # Given
    config = VideoDumperConfiguration("color.mkv", "depth.mkv", 28, 28, 60, 0)

    # When
    video_dumper = DummyVideoDumper("testpath", config)

    # Then
    assert video_dumper._color_path == os.path.join("testpath", "color.mkv")  # pyright: ignore
    assert video_dumper._depth_path == os.path.join("testpath", "depth.mkv")  # pyright: ignore


@dataclass
class DummyDiskStat:
    f_bavail: int
    f_frsize: int


def test__video_dumper__check_available_disk_space_correct(
    caplog: LogCaptureFixture,
):
    # statvfs limited to UNIX systems
    os.statvfs = lambda x: DummyDiskStat(1001, 1024)  # type: ignore

    # Given
    config = VideoDumperConfiguration("color.mkv", "depth.mkv", 28, 28, 60, 1000)
    video_dumper = DummyVideoDumper("testpath", config)

    # When
    available_space = video_dumper._available_disk_space()  # type: ignore[reportPrivateUsage]

    # Then
    assert available_space == 1001


def test__video_dumper__raises_error_on_wrong_dimensions():
    # Given
    color_arr: npt.NDArray[np.uint8] = np.ones(shape=(29, 27), dtype=np.uint8)
    depth_arr: npt.NDArray[np.uint16] = np.ones(shape=(28, 28), dtype=np.uint16)
    frame = DummyFrameset(color_arr, depth_arr, DummyTimestamp(0), "intrinsics")
    config = VideoDumperConfiguration("color.mkv", "depth.mkv", 28, 28, 60, 0)
    video_dumper = DummyVideoDumper("testpath", config)

    # When
    with pytest.raises(ValueError) as exc_info:
        video_dumper.add_frame(frame)

    # Then
    assert str(exc_info.value) == "Expected image dimension to be (28, 28), but got (29, 27)."
