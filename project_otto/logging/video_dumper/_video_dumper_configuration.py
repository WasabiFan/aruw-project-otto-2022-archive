from dataclasses import dataclass


@dataclass
class VideoDumperConfiguration:
    """
    Configuration for VideoDumper.

    Args:
        num_frames_per_video_chunk: Number of frames to be saved in each video chunk
        frame_rate: FPS of input frames and output video
    """

    # Seconds x Frame rate
    num_frames_per_video_chunk: int
    frame_rate: int
    save_dir: str
