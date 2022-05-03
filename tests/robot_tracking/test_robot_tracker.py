import math
import random
from typing import List

import numpy as np

from project_otto.frames import WorldFrame
from project_otto.robot_clustering import RobotClusterer, RobotClustererConfiguration
from project_otto.spatial import MeasuredPosition, Position, Vector
from project_otto.target_tracker import TrackedTarget
from project_otto.time import Duration
from project_otto.timestamps import JetsonTimestamp
from tests._test_utils.interval_timestamp_generator import IntervalTimestampGenerator


class FakeTrackedTarget(TrackedTarget):
    def __init__(
        self,
        initial_timestamp: JetsonTimestamp,
        instance_id: int,
        position: Position[WorldFrame],
        velocity: Vector[WorldFrame],
    ):
        self._latest_update_timestamp = initial_timestamp
        self._instance_id = instance_id
        self._velocity = velocity
        self._position = position

    @property
    def latest_estimated_position(self) -> Position[WorldFrame]:
        return self._position

    @property
    def latest_estimated_velocity(self) -> Vector[WorldFrame]:
        return self._velocity

    @property
    def latest_update_timestamp(self) -> JetsonTimestamp:
        return self._latest_update_timestamp

    def set_latest_update_timestamp(self, timestamp: JetsonTimestamp) -> "FakeTrackedTarget":
        self._latest_update_timestamp = timestamp
        return self

    def extrapolate_position(self, timestamp: JetsonTimestamp) -> Position[WorldFrame]:
        raise NotImplementedError()

    def update_from_new_position_measurement(
        self, measurement: MeasuredPosition[WorldFrame], timestamp: JetsonTimestamp
    ):
        raise NotImplementedError()

    def update_from_extrapolation(self, timestamp: JetsonTimestamp):
        raise NotImplementedError()


def one_second_interval_jetson_timestamp_generator() -> IntervalTimestampGenerator[JetsonTimestamp]:
    return IntervalTimestampGenerator(
        JetsonTimestamp(0), Duration(1_000_000), lambda x: JetsonTimestamp(x)
    )


def test__full_integration__finds_centers_two_spinning():
    # Given
    rand = random.Random(42)
    steps = 100

    zero_velocity: Vector[WorldFrame] = Vector(0.0, 0.0, 0.0)
    generator = one_second_interval_jetson_timestamp_generator()

    a_center: Position[WorldFrame] = Position(3.0, 3.0, 1.0)
    b_center: Position[WorldFrame] = Position(-3.0, -3.0, 1.0)

    a: List[Position[WorldFrame]] = []
    b0: List[Position[WorldFrame]] = []
    b1: List[Position[WorldFrame]] = []

    for i in range(steps):
        t: float = (i / steps) * 4 * math.pi
        a.append(a_center + 0.25 * Vector[WorldFrame](math.cos(t), math.sin(t), 0.0))

        b0.append(b_center + 0.25 * Vector[WorldFrame](math.cos(-t), math.sin(-t), 0.0))
        b1.append(b_center + 0.25 * Vector[WorldFrame](math.sin(-t), -math.cos(-t), 0.0))

    center_tracker = RobotClusterer[FakeTrackedTarget].from_config(
        RobotClustererConfiguration(
            min_radius=0.05,
            max_radius=1.0,
            age_limit=Duration(2_000_000),
            interpolation_coefficient=0.01,
        )
    )

    for a_i, b0_i, b1_i in zip(a, b0, b1):
        current_time: JetsonTimestamp = generator.next_timestamp()

        targets = [
            FakeTrackedTarget(current_time, 0, a_i, zero_velocity),
            FakeTrackedTarget(current_time, 1, b0_i, zero_velocity),
            FakeTrackedTarget(current_time, 2, b1_i, zero_velocity),
        ]

        rand.shuffle(targets)

        center_tracker.update(targets, current_time)

        # Then
        assert len(center_tracker.centers) == 2

    c0, c1 = center_tracker.centers

    absolute_epsilon = 0.1

    assert (
        np.allclose(c0.as_tuple(), a_center.as_tuple(), atol=absolute_epsilon)
        and np.allclose(c1.as_tuple(), b_center.as_tuple(), atol=absolute_epsilon)
    ) or (
        np.allclose(c0.as_tuple(), b_center.as_tuple(), atol=absolute_epsilon)
        and np.allclose(c1.as_tuple(), a_center.as_tuple(), atol=absolute_epsilon)
    )
