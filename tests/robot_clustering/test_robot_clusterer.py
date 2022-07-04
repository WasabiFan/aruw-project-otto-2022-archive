import math
import random
from typing import List

import numpy as np

from project_otto.frames import WorldFrame
from project_otto.robot_clustering import ObserverState, RobotClusterer, RobotClustererConfiguration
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


def visible_plate_positions(
    observer_state: ObserverState[WorldFrame],
    true_center: Position[WorldFrame],
    true_radius: float,
    step: int,
    total_steps: int,
    revolutions: int = 8,
) -> List[Position[WorldFrame]]:
    t: float = (step / total_steps) * revolutions * math.pi

    def plate_from_offset(offset: float) -> Position[WorldFrame]:
        return true_center + true_radius * Vector[WorldFrame](
            math.cos(t + offset), math.sin(t + offset), 0.0
        )

    plates = [
        plate_from_offset(offset=0.0 * math.pi),
        plate_from_offset(offset=0.5 * math.pi),
        plate_from_offset(offset=1.0 * math.pi),
        plate_from_offset(offset=1.5 * math.pi),
    ]

    p0, p1, _, _ = sorted(plates, key=lambda x: Position.distance(x, observer_state.position))
    return [p0, p1]


def test__full_integration__finds_centers_two_spinning():
    # Given
    rand = random.Random(42)
    steps = 1024

    observer_state = ObserverState(Position[WorldFrame].of_origin())
    zero_velocity: Vector[WorldFrame] = Vector(0.0, 0.0, 0.0)
    generator = one_second_interval_jetson_timestamp_generator()

    a_center: Position[WorldFrame] = Position(3.0, 3.0, 1.0)
    b_center: Position[WorldFrame] = Position(-3.0, -3.0, 1.0)
    radius = 0.25

    center_tracker = RobotClusterer[FakeTrackedTarget].from_config(
        RobotClustererConfiguration(
            radius_prior=0.3,
            min_radius=0.05,
            max_radius=1.0,
            age_limit=Duration(2_000_000),
            interpolation_coefficient=0.01,
            drag_radius_scale=0.75,
        )
    )

    for step in range(steps):
        current_time: JetsonTimestamp = generator.next_timestamp()

        a0, a1 = visible_plate_positions(observer_state, a_center, radius, step, steps)
        b0, b1 = visible_plate_positions(observer_state, b_center, radius, step, steps)

        targets = [
            FakeTrackedTarget(current_time, 0, a0, zero_velocity),
            FakeTrackedTarget(current_time, 1, a1, zero_velocity),
            FakeTrackedTarget(current_time, 2, b0, zero_velocity),
            FakeTrackedTarget(current_time, 3, b1, zero_velocity),
        ]

        rand.shuffle(targets)

        center_tracker.update(observer_state, targets, current_time)

        # Then
        assert len(center_tracker.centers) == 2

    s0, s1 = center_tracker.orbits
    t0, t1 = center_tracker.targets(observer_state)

    assert t0 == s0.nearest(observer_state.position)
    assert t1 == s1.nearest(observer_state.position)

    assert np.allclose(radius, s0.radius) and np.allclose(radius, s1.radius)

    assert (
        np.allclose(s0.center.as_tuple(), a_center.as_tuple())
        and np.allclose(s1.center.as_tuple(), b_center.as_tuple())
    ) or (
        np.allclose(s0.center.as_tuple(), b_center.as_tuple())
        and np.allclose(s1.center.as_tuple(), a_center.as_tuple())
    )
