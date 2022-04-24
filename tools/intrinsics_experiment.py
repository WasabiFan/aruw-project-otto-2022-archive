"""
Tests that a rebuilt intrinsics object is equivalent to the original.
"""
from project_otto.framesources import RealsenseConfig, RealsenseFramesetSource, RealsenseIntrinsics
from project_otto.geometry import Point

config = RealsenseConfig()
source = RealsenseFramesetSource(config)
intrinsics = RealsenseIntrinsics.from_rs_intrinsics(source.color_intrinsics)
dict1 = intrinsics.as_dict()

rebuilt_intrinsics = RealsenseIntrinsics.from_dict(dict1)
rebuilt_intrinsics_obj = rebuilt_intrinsics.as_rs_intrinsics()


print(intrinsics)
print(rebuilt_intrinsics)
assert intrinsics == rebuilt_intrinsics


frame = source.wait_for_frames()
pos1 = frame.point_to_position(Point(320, 320), 0.5)

frame.intrinsics = rebuilt_intrinsics_obj
pos2 = frame.point_to_position(Point(320, 320), 0.5)

print(pos1, pos2)
assert pos1 == pos2


print("Success.")
