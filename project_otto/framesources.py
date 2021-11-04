"""
FrameSources definitions specific to Project Otto.

Example::

    class RealsenseFramesetSource(FramesetType, metaclass=abc.ABCMeta):
        def wait_for_frames(self) -> FramesetType:
            raise NotImplementedError
"""
