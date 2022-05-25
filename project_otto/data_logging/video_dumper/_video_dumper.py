import abc
import os
from abc import abstractmethod
from typing import Generic, TypeVar

import numpy as np
import numpy.typing as npt

from project_otto.image import Frameset
from project_otto.spatial import Frame
from project_otto.time import TimeDomain, Timestamp

from ._video_dumper_configuration import VideoDumperConfiguration

FramesetType = TypeVar("FramesetType", bound="Frameset[Frame, Timestamp[TimeDomain]]")


class VideoDumper(Generic[FramesetType], metaclass=abc.ABCMeta):
    """
    Saves a stream of frames to a given directory as chunks of video.

    A VideoDumper saves both RGB and depth data for a stream of frames into color and depth video.

    Args:
        save_dir: the path to the directory in which this session's video is to be stored
        config: configuration settings for the video dumper
    """

    # Buffer frames = FPS x video chunk length (seconds)
    _config: VideoDumperConfiguration
    _save_dir: str

    def __init__(self, save_dir: str, config: VideoDumperConfiguration):

        self._config = config
        self._save_dir = save_dir
        self._max_buffers = self._config.max_frames_in_buffer
        self._color_height = self._config.image_height
        self._color_width = self._config.image_width
        self._depth_height = self._config.image_height
        self._depth_width = self._config.image_width
        self._color_path = os.path.join(save_dir, self._config.color_vid_name)
        self._depth_path = os.path.join(save_dir, self._config.depth_vid_name)

        self._reserved_free_disk_space_kbyte = self._config.reserved_free_disk_space_kbyte

        self._frame_index: int = 0

    def add_frame(self, frame_set: FramesetType):
        """
        Adds a new frame to videos.

        Args:
            frame_set: Frameset to add.
        """
        if (self._color_height, self._color_width) != frame_set.color.shape[:2]:
            raise ValueError(
                f"Expected image dimension to be {(self._color_height, self._color_width)}, but "
                + f"got {frame_set.color.shape[:2]}."
            )

        self._save_frame(frame_set.color, frame_set.depth, frame_set.time)
        self._frame_index += 1

    @abstractmethod
    def _save_frame(
        self,
        color_frame: npt.NDArray[np.uint8],
        depth_frame: npt.NDArray[np.uint16],
        timestamp: Timestamp[TimeDomain],
    ):
        """
        Saves a new frame to the current video file.
        """
        pass

    def check_for_messages(self):
        """
        Checks for messages in bus and logs messages accordingly.
        """
        pass

    def _available_disk_space(self) -> int:
        """
        Return the available disk space in kB.
        """
        os_info = os.statvfs(self._save_dir)  # type: ignore
        return int(os_info.f_bavail * os_info.f_frsize / 1024)

    def stop_if_out_of_disk_space(self):
        """
        Checks if available disk space is less than reserved amount and terminates dumping if true.
        """
        pass

    def stop(self):
        """
        Sends signal to pipeline to stop and waits for acknowledgement.
        """
        pass
