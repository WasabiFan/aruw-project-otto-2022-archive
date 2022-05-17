from dataclasses import dataclass

from ._video_dumper_configuration import VideoDumperConfiguration


@dataclass
class SpaceAwareDiskVideoDumperConfiguration(VideoDumperConfiguration):
    """
    Configuration for SpaceAwareDiskVideoDumper.

    Args:
        reserved_free_disk_space_kbyte: minimum avaible disk space to dump next video chunk.
    """

    reserved_free_disk_space_kbyte: int
