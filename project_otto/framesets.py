"""
Frameset definitions specific to Project Otto.

Example::

    class RealsenseFrameset(Frameset[ColorCameraFrame, JetsonTimestamp], metaclass=abc.ABCMeta):
        def project(self, pos: Position[ColorCameraFrame]) -> Point[Any]:
            return Point(1, 1)

        def deproject(self, pt: Point[Any]) -> Position[ColorCameraFrame]:
            return Position(1, 1, 1)
"""
