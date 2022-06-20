import logging  # noqa
from typing import Any, Optional, TypeVar

import numpy as np
import numpy.typing as npt

from project_otto.image import Frameset
from project_otto.spatial import Frame
from project_otto.time import TimeDomain, Timestamp

from ._video_dumper import VideoDumper
from ._video_dumper_configuration import VideoDumperConfiguration

# isort: split
import gi  # type: ignore

gi.require_version("Gst", "1.0")
import gi.repository.Gst as gst  # type: ignore  # noqa: E402, N813

FramesetType = TypeVar("FramesetType", bound="Frameset[Frame, Timestamp[TimeDomain]]")
TimeType = TypeVar("TimeType", bound="Timestamp[TimeDomain]", covariant=True)


# TODO: Realsense? https://github.com/WKDSMRT/realsense-gstreamer


def _try_make_element(plugin_name: str) -> gst.Element:  # type: ignore
    element: Any
    if not (element := gst.ElementFactory.make(plugin_name)):
        raise Exception(f"Failed to load plugin {plugin_name}.")
    return element


def _try_link(src: gst.Element, dest: gst.Element, caps: Optional[gst.Caps] = None):
    if caps is None:
        if not src.link(dest):
            raise Exception(f"Failed to link {src.get_name()} to {dest.get_name()}")
    else:
        if not src.link_filtered(dest, caps):
            raise Exception(
                f"Failed to link {src.get_name()} to {dest.get_name()} with capability "
                + f"{caps.to_string()}."
            )


class HWAccelVideoDumper(VideoDumper[FramesetType]):
    """
    Hardware-accelerated video dumper.

    Saves color and depth frames as videos in the specified directories. Uses NVENC for hardware
    acceleration. Video metadata is NOT written if the dumper is not allowed to end gracefully;
    recoverable using the command `ffmpeg -i <input>.mkv -c:v copy -c:a copy <output>.mkv`.

    Args:
        save_dir: the directory to save videos to.
        config: config.
    """

    def __init__(self, save_dir: str, config: VideoDumperConfiguration):

        super().__init__(save_dir, config)

        self._start_timestamp = None
        self._eos_encountered = False

        # Init GStreamer
        gst.init()

        self.pipeline = gst.Pipeline.new("pipeline")

        # ------------------- Add elements ------------------- #

        channels = 3
        max_bytes_in_buffer = channels * self._color_height * self._color_width * self._max_buffers

        # Application-accessible source
        self.color_src = _try_make_element("appsrc")
        self.color_src.set_property("format", gst.Format.TIME)
        self.color_src.set_property(
            "caps",
            gst.Caps.from_string(  # type: ignore
                f"video/x-raw,format=(string)BGR,width={self._color_width},height="
                + f"{self._color_height},framerate=0/1"
            ),
        )
        self.color_src.set_property("max-bytes", max_bytes_in_buffer)
        self.color_src.connect("enough-data", self._on_buffer_warning)
        self.pipeline.add(self.color_src)

        # Raw color video data converter
        self.color_vid_converter = _try_make_element("videoconvert")
        self.pipeline.add(self.color_vid_converter)

        # Conversion to GPU memory
        self.nvid_converter = _try_make_element("nvvidconv")
        self.pipeline.add(self.nvid_converter)

        # HW accelerated H264 encoder implementation
        self.h264_encoder = _try_make_element("nvv4l2h264enc")
        self.pipeline.add(self.h264_encoder)

        # H264 parser
        self.h264_parser = _try_make_element("h264parse")
        self.pipeline.add(self.h264_parser)

        # Matroska muxer good for frame prediction codecs like h264, allows variable frame rate
        self.mkv_muxer = _try_make_element("matroskamux")
        self.pipeline.add(self.mkv_muxer)

        # Color file sink
        self.color_file_sink = _try_make_element("filesink")
        self.color_file_sink.set_property("location", self._color_path)
        self.pipeline.add(self.color_file_sink)

        # ----------------- Link elements ------------------ #

        _try_link(self.color_src, self.color_vid_converter)
        _try_link(self.color_vid_converter, self.nvid_converter)
        _try_link(self.nvid_converter, self.h264_encoder)
        _try_link(self.h264_encoder, self.h264_parser)
        _try_link(self.h264_parser, self.mkv_muxer)
        _try_link(self.mkv_muxer, self.color_file_sink)

        self.bus = self.pipeline.get_bus()

        self.pipeline.set_state(gst.State.READY)

        timeout = 1000  # timeout in microseconds
        while (state := self.pipeline.get_state(timeout))[0] != gst.StateChangeReturn.SUCCESS:  # type: ignore  # noqa: E501, BLK100
            if state[0] == gst.StateChangeReturn.FAILURE:
                raise Exception("Failed to initialize pipeline.")

        logging.info("Video dumper pipeline initialized successfully.")

        self.pipeline.set_state(gst.State.PLAYING)

        # Pipeline requires data to be fed before it decides the state has changed successfully?

    def check_for_messages(self):
        """
        Checks for messages in bus and logs messages accordingly.
        """
        if (message := self.bus.pop()) is not None:  # type: ignore

            if message.type == gst.MessageType.ERROR:
                err, debug = message.parse_error()  # type: ignore
                self.pipeline.set_state(gst.State.NULL)
                logging.error(
                    f"Video dumper: {message.src.get_name()} - {err.message} Debug info: {debug}"
                )

            elif message.type == gst.MessageType.WARNING:
                warn, debug = message.parse_warning()  # type: ignore
                logging.warning(
                    f"Video dumper: {message.src.get_name()} - {warn.message} Debug info: {debug}"
                )

            elif message.type == gst.MessageType.STREAM_STATUS:
                msg_type, owner = message.parse_stream_status()  # type: ignore
                logging.info(f"Video dumper stream status: {owner.get_name()} - {msg_type}.")

            elif message.type == gst.MessageType.STATE_CHANGED:
                old, new, pending = message.parse_state_changed()  # type: ignore
                logging.info(
                    f"Video dumper state change: {message.src.get_name()} - From "
                    + f"{gst.Element.state_get_name(old)} to {gst.Element.state_get_name(new)}, "
                    + f"pending {gst.Element.state_get_name(pending)}."
                )

            elif message.type == gst.MessageType.EOS:
                self._eos_encountered = True
                logging.info(f"Video dumper ended after writing {self._frame_index + 1} frames.")
                self.pipeline.set_state(gst.State.NULL)

            else:
                logging.info(f"Video dumper received message of type {message.type}.")

    def _on_buffer_warning(self, _):
        """
        Callback function for buffer size warning.
        """
        logging.warning(f"Video dumper queue exceeding {self._max_buffers} frames.")

    def _save_frame(
        self,
        color_frame: npt.NDArray[np.uint8],
        depth_frame: npt.NDArray[np.uint16],
        timestamp: Timestamp[TimeDomain],
    ):
        """
        Takes in BGR arrays of shape (H, W, C) and pushes them as an BGR byte stream.
        """
        if self._start_timestamp is None:
            self._start_timestamp = timestamp
        data = gst.Buffer.new_wrapped(color_frame.tobytes())  # type: ignore
        data.offset = self._frame_index
        data.offset_end = self._frame_index + 1
        data.pts = (timestamp - self._start_timestamp).duration_microsecs * 1e3

        self.color_src.emit("push-buffer", data)

    def stop_if_out_of_disk_space(self):
        """
        Checks if available disk space is less than reserved amount and terminates dumping if true.
        """
        if (
            self._available_disk_space() < self._reserved_free_disk_space_kbyte
            and not self._eos_encountered
        ):
            logging.warning(
                "Stopped saving video due to lack of disk space. The current disk space is "
                + f"{self._available_disk_space()} kB."
            )

            self.color_src.emit("end-of-stream")

    def stop(self):
        """
        Sends signal to pipeline to stop and waits for acknowledgement.
        """
        self.color_src.emit("end-of-stream")
        while not self._eos_encountered:
            self.check_for_messages()
