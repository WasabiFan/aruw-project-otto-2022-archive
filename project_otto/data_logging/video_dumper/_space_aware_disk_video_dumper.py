import logging
import os
from typing import List, Tuple

import numpy as np
import numpy.typing as npt

from ._disk_video_dumper import DiskVideoDumper, FramesetType
from ._space_aware_disk_video_dumper_configuration import SpaceAwareDiskVideoDumperConfiguration


class SpaceAwareDiskVideoDumper(DiskVideoDumper[FramesetType]):
    """
    VideoDumper that saves video chunks to disk when disk has more space than threshold in config.

    Args:
        config: configuration settings for the SpaceAwareDiskVideodumper
    """

    _config: SpaceAwareDiskVideoDumperConfiguration

    def __init__(self, save_dir: str, config: SpaceAwareDiskVideoDumperConfiguration):
        super(SpaceAwareDiskVideoDumper, self).__init__(save_dir, config)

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
        Passes parameters to this method of super class if disk has more space than threshold.

        This wrapper method is necessary in order to be stubbud for unit testing.

        Args:
            video_path: path to save the video
            frame_queue: queue of frame sets to be saved to the video, in order
            dims: dimensions of the image
            frame_rate: FPS of output video
        """
        if self._available_disk_space() > self._config.reserved_free_disk_space_kbyte:
            super()._dispatch_save_chunk_job(
                depth_video_path, color_video_path, color_frames, depth_frames, dims, frame_rate
            )
        else:
            logging.warning(
                f"Stopped dumping video: {self._video_index}."
                + " Disk does not have enough space."
                + f" The current disk space is {self._available_disk_space()} kbyte."
            )

    def _available_disk_space(self) -> int:
        """
        Return the available disk space in kbyte.
        """
        os_info = os.statvfs(self._save_dir)
        return int(os_info.f_bavail * os_info.f_frsize / 1024)
