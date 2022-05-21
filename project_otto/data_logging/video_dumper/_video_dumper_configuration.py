from dataclasses import dataclass


@dataclass
class VideoDumperConfiguration:
    """
    Configuration for BatchVideoDumper.

    Args:
        color_vid_name: Name of the color video. Should have mkv extension.
        depth_vid_name: Name of the depth video. Should have mkv extension.
        image_height: Height of video frames. Depth and color videos have identical dimensions.
        image_width: Width of video frames.
        max_frames_in_buffer: Number of queued frames allowed before warning.
        reserved_free_disk_space_kbyte: minimum avaible disk space to dump next video chunk.
    """

    color_vid_name: str
    depth_vid_name: str
    image_height: int
    image_width: int
    max_frames_in_buffer: int
    reserved_free_disk_space_kbyte: int
