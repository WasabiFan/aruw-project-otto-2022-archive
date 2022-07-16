from typing import Optional, Sequence

from project_otto.beyblade_identification import BeybladeIdentifier, BeybladeIdentifierConfiguration
from project_otto.frames import WorldFrame
from project_otto.spatial import MeasuredPosition, Position, Vector
from project_otto.target_selection import ScoredTarget, TargetSelector, TargetSelectorUpdateState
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

    def set_position(self, position: Position[WorldFrame]) -> "FakeTrackedTarget":
        self._position = position
        return self

    def update_from_new_position_measurement(
        self, measurement: MeasuredPosition[WorldFrame], timestamp: JetsonTimestamp
    ):
        super(FakeTrackedTarget, self).update_from_new_position_measurement(measurement, timestamp)

    def update_from_extrapolation(self, timestamp: JetsonTimestamp):
        raise NotImplementedError

    def extrapolate_position(self, timestamp: JetsonTimestamp) -> Position[WorldFrame]:
        raise NotImplementedError


def get_identifier_configuration() -> BeybladeIdentifierConfiguration:
    return BeybladeIdentifierConfiguration(
        max_radius=1.0,
        pulse_indicator_target_radius=0.1,
        pulse_interpolation_coefficient=0.85,
        pulse_interval_prior=Duration.from_seconds(0.05),
        pulse_duration_prior=Duration.from_seconds(0.001),
        relative_velocity_magnitude_threshold=2.0,
        enter_interpolation_coefficient=0.25,
        exit_interpolation_coefficient=0.75,
        indicator_threshold=0.85,
        indicator_z_rejection_threshold=0.6,
    )


def one_second_interval_jetson_timestamp_generator() -> IntervalTimestampGenerator[JetsonTimestamp]:
    return IntervalTimestampGenerator(
        JetsonTimestamp(0), Duration(1_000_000), lambda x: JetsonTimestamp(x)
    )


def nearest_target_selector(
    position: Position[WorldFrame], targets: Sequence[FakeTrackedTarget]
) -> Optional[ScoredTarget[FakeTrackedTarget]]:
    target = min(
        targets,
        default=None,
        key=lambda x: Position.distance(position, x.latest_estimated_position),
    )
    if target is None:
        return None

    score = Position.distance(position, target.latest_estimated_position)

    return ScoredTarget(target, score)


def test__update__empty_update_state_targets_are_none():
    # Given
    our_position = Position[WorldFrame](0.5, 0.5, 0.5)

    selector = TargetSelector(
        BeybladeIdentifier[FakeTrackedTarget](get_identifier_configuration()), max_radius=0.5
    )

    # Then
    assert selector.plate_target is None
    assert selector.robot_target is None
    assert selector.target is None
    assert selector.target_with_score is None

    # When
    selector.update(
        TargetSelectorUpdateState(
            robot_selector=lambda targets: nearest_target_selector(our_position, targets),
            plate_selector=lambda targets: nearest_target_selector(our_position, targets),
            robots=[],
            plates=[],
        )
    )

    # Then
    assert selector.plate_target is None
    assert selector.robot_target is None
    assert selector.target is None
    assert selector.target_with_score is None


def test__update__one_robot_target_no_plate_targets_target_is_robot():
    # Given
    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()

    our_position = Position[WorldFrame](0.5, 0.5, 0.5)

    robot = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.0, 0.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    selector = TargetSelector(
        BeybladeIdentifier[FakeTrackedTarget](get_identifier_configuration()), max_radius=0.5
    )
    selector.update(
        TargetSelectorUpdateState(
            robot_selector=lambda targets: nearest_target_selector(our_position, targets),
            plate_selector=lambda targets: nearest_target_selector(our_position, targets),
            robots=[robot],
            plates=[],
        )
    )

    # Then
    assert selector.target is robot


def test__update__beyblading_robot_target_is_plate_after_one_step():
    # Given
    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()

    our_position = Position[WorldFrame](0.5, 0.5, 0.5)

    robot = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.0, 0.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    plate = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.1, 0.1, 0.1]),
        velocity=Vector.from_values([2.0, 1.0, 0.0]),
    )

    selector = TargetSelector(
        BeybladeIdentifier[FakeTrackedTarget](get_identifier_configuration()), max_radius=0.5
    )
    selector.update(
        TargetSelectorUpdateState(
            robot_selector=lambda targets: nearest_target_selector(our_position, targets),
            plate_selector=lambda targets: nearest_target_selector(our_position, targets),
            robots=[robot],
            plates=[plate],
        )
    )

    # Then
    assert selector.target is plate


def test__update__beyblading_robot_target_is_robot_after_many_steps():
    # Given

    steps = 1024

    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()

    our_position = Position[WorldFrame](0.5, 0.5, 0.5)

    robot = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.0, 0.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    plate = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.1, 0.1, 0.1]),
        velocity=Vector.from_values([2.0, 1.0, 0.0]),
    )

    selector = TargetSelector(
        BeybladeIdentifier[FakeTrackedTarget](get_identifier_configuration()), max_radius=0.5
    )

    for _ in range(steps):
        current_time = generator.next_timestamp()

        selector.update(
            TargetSelectorUpdateState(
                robot_selector=lambda targets: nearest_target_selector(our_position, targets),
                plate_selector=lambda targets: nearest_target_selector(our_position, targets),
                robots=[robot.set_latest_update_timestamp(current_time)],
                plates=[plate.set_latest_update_timestamp(current_time)],
            )
        )
    # Then
    assert selector.target is robot


def test__update__selects_robot_associated_plate_over_better_plate_over_many_steps():
    # Given
    steps = 1024
    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()

    our_position = Position[WorldFrame](0.5, 0.5, 0.5)

    robot = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([10.0, 0.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    plate_0 = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([10.0, 0.1, 0.1]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    plate_1 = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.0, 0.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    selector = TargetSelector(
        BeybladeIdentifier[FakeTrackedTarget](get_identifier_configuration()), max_radius=0.5
    )

    for _ in range(steps):
        current_time = generator.next_timestamp()

        selector.update(
            TargetSelectorUpdateState(
                robot_selector=lambda targets: nearest_target_selector(our_position, targets),
                plate_selector=lambda targets: nearest_target_selector(our_position, targets),
                robots=[robot.set_latest_update_timestamp(current_time)],
                plates=[
                    plate_0.set_latest_update_timestamp(current_time),
                    plate_1.set_latest_update_timestamp(current_time),
                ],
            )
        )
        selector.reselect()

        # Then
        assert selector.target is plate_0


def test__update__selects_better_plate_over_many_steps_when_both_have_associated_robots():
    # Given
    steps = 1024
    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()

    our_position = Position[WorldFrame](0.5, 0.5, 0.5)

    robot_0 = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([10.0, 0.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    robot_1 = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.1, 0.1, 0.1]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    plate_0 = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([10.0, 0.1, 0.1]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    plate_1 = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.0, 0.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    selector = TargetSelector(
        BeybladeIdentifier[FakeTrackedTarget](get_identifier_configuration()), max_radius=0.5
    )

    for _ in range(steps):
        current_time = generator.next_timestamp()

        selector.update(
            TargetSelectorUpdateState(
                robot_selector=lambda targets: nearest_target_selector(our_position, targets),
                plate_selector=lambda targets: nearest_target_selector(our_position, targets),
                robots=[
                    robot_0.set_latest_update_timestamp(current_time),
                    robot_1.set_latest_update_timestamp(current_time),
                ],
                plates=[
                    plate_0.set_latest_update_timestamp(current_time),
                    plate_1.set_latest_update_timestamp(current_time),
                ],
            )
        )

        selector.reselect()

        # Then
        assert selector.target is plate_1


def test__update__selects_better_robot_over_when_both_have_associated_robots_one_is_beyblading():
    # Given
    steps = 1024
    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()

    our_position = Position[WorldFrame](0.5, 0.5, 0.5)

    robot_0 = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([10.0, 0.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    robot_1 = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.1, 0.1, 0.1]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    plate_0 = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([10.0, 0.1, 0.1]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    plate_1 = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.0, 0.0, 0.0]),
        velocity=Vector.from_values([5.0, 5.0, 0.0]),
    )

    selector = TargetSelector(
        BeybladeIdentifier[FakeTrackedTarget](get_identifier_configuration()), max_radius=0.5
    )

    for _ in range(steps):
        current_time = generator.next_timestamp()

        selector.update(
            TargetSelectorUpdateState(
                robot_selector=lambda targets: nearest_target_selector(our_position, targets),
                plate_selector=lambda targets: nearest_target_selector(our_position, targets),
                robots=[
                    robot_0.set_latest_update_timestamp(current_time),
                    robot_1.set_latest_update_timestamp(current_time),
                ],
                plates=[
                    plate_0.set_latest_update_timestamp(current_time),
                    plate_1.set_latest_update_timestamp(current_time),
                ],
            )
        )

        selector.reselect()

        # Then
        assert selector.target is robot_1 or selector.target is plate_1

    # Then
    assert selector.target is robot_1


def test__update__auto_reselects_worse_robot_when_better_robot_not_available():
    # Given
    steps = 1024
    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()

    our_position = Position[WorldFrame](0.5, 0.5, 0.5)

    robot_0 = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([10.0, 0.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    robot_1 = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.1, 0.1, 0.1]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    plate_0 = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([10.0, 0.1, 0.1]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    plate_1 = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.0, 0.0, 0.0]),
        velocity=Vector.from_values([5.0, 5.0, 0.0]),
    )

    selector = TargetSelector(
        BeybladeIdentifier[FakeTrackedTarget](get_identifier_configuration()), max_radius=0.5
    )

    for _ in range(steps):
        current_time = generator.next_timestamp()

        selector.update(
            TargetSelectorUpdateState(
                robot_selector=lambda targets: nearest_target_selector(our_position, targets),
                plate_selector=lambda targets: nearest_target_selector(our_position, targets),
                robots=[
                    robot_0.set_latest_update_timestamp(current_time),
                    robot_1.set_latest_update_timestamp(current_time),
                ],
                plates=[
                    plate_0.set_latest_update_timestamp(current_time),
                    plate_1.set_latest_update_timestamp(current_time),
                ],
            )
        )

        # Then
        assert selector.target is robot_1 or selector.target is plate_1

    # Then
    assert selector.target is robot_1

    current_time = generator.next_timestamp()

    selector.update(
        TargetSelectorUpdateState(
            robot_selector=lambda targets: nearest_target_selector(our_position, targets),
            plate_selector=lambda targets: nearest_target_selector(our_position, targets),
            robots=[robot_0.set_latest_update_timestamp(current_time)],
            plates=[plate_0.set_latest_update_timestamp(current_time)],
        )
    )

    # Then
    assert selector.target is plate_0


def test__update__reselects_plates_on_every_update():
    # Given
    steps = 1024
    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()

    our_position = Position[WorldFrame](0.5, 0.5, 0.5)

    closer_position = Position[WorldFrame](0.1, 0.1, 0.1)
    further_position = Position[WorldFrame](-0.1, -0.1, -0.1)

    robot_0 = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.0, 0.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    plate_0 = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.0, 0.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    plate_1 = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=further_position,
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    selector = TargetSelector(
        BeybladeIdentifier[FakeTrackedTarget](get_identifier_configuration()), max_radius=0.5
    )

    for i in range(steps):
        current_time = generator.next_timestamp()

        if i % 2 == 0:
            _ = plate_1.set_position(further_position)
        else:
            _ = plate_1.set_position(closer_position)

        selector.update(
            TargetSelectorUpdateState(
                robot_selector=lambda targets: nearest_target_selector(our_position, targets),
                plate_selector=lambda targets: nearest_target_selector(our_position, targets),
                robots=[
                    robot_0.set_latest_update_timestamp(current_time),
                ],
                plates=[
                    plate_0.set_latest_update_timestamp(current_time),
                    plate_1.set_latest_update_timestamp(current_time),
                ],
            )
        )

        # Then
        assert selector.target is [plate_0, plate_1][i % 2]


def test__update__one_robot_robot_target_is_robot_after_one_step():
    # Given

    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()

    our_position = Position[WorldFrame](0.5, 0.5, 0.5)

    robot = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.0, 0.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    plate = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.1, 0.1, 0.1]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    selector = TargetSelector(
        BeybladeIdentifier[FakeTrackedTarget](get_identifier_configuration()), max_radius=0.5
    )

    current_time = generator.next_timestamp()

    selector.update(
        TargetSelectorUpdateState(
            robot_selector=lambda targets: nearest_target_selector(our_position, targets),
            plate_selector=lambda targets: nearest_target_selector(our_position, targets),
            robots=[robot.set_latest_update_timestamp(current_time)],
            plates=[plate.set_latest_update_timestamp(current_time)],
        )
    )

    # Then
    assert selector.robot_target is robot


def test__update__one_robot_robot_target_is_robot_after_many_steps():
    # Given
    steps = 1024
    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()

    our_position = Position[WorldFrame](0.5, 0.5, 0.5)

    robot = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.0, 0.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    plate = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.1, 0.1, 0.1]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    selector = TargetSelector(
        BeybladeIdentifier[FakeTrackedTarget](get_identifier_configuration()), max_radius=0.5
    )

    for _ in range(steps):
        current_time = generator.next_timestamp()

        selector.update(
            TargetSelectorUpdateState(
                robot_selector=lambda targets: nearest_target_selector(our_position, targets),
                plate_selector=lambda targets: nearest_target_selector(our_position, targets),
                robots=[robot.set_latest_update_timestamp(current_time)],
                plates=[plate.set_latest_update_timestamp(current_time)],
            )
        )

    # Then
    assert selector.robot_target is robot


def test__update__one_robot_plate_pair_plate_target_is_plate_after_one_step():
    # Given

    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()

    our_position = Position[WorldFrame](0.5, 0.5, 0.5)

    robot = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.0, 0.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    plate = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.1, 0.1, 0.1]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    selector = TargetSelector(
        BeybladeIdentifier[FakeTrackedTarget](get_identifier_configuration()), max_radius=0.5
    )

    current_time = generator.next_timestamp()

    selector.update(
        TargetSelectorUpdateState(
            robot_selector=lambda targets: nearest_target_selector(our_position, targets),
            plate_selector=lambda targets: nearest_target_selector(our_position, targets),
            robots=[robot.set_latest_update_timestamp(current_time)],
            plates=[plate.set_latest_update_timestamp(current_time)],
        )
    )

    # Then
    assert selector.plate_target is plate


def test__update__one_robot_plate_pair_plate_target_is_plate_after_many_steps():
    # Given
    steps = 1024
    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()

    our_position = Position[WorldFrame](0.5, 0.5, 0.5)

    robot = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.0, 0.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    plate = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.1, 0.1, 0.1]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    selector = TargetSelector(
        BeybladeIdentifier[FakeTrackedTarget](get_identifier_configuration()), max_radius=0.5
    )

    for _ in range(steps):
        current_time = generator.next_timestamp()

        selector.update(
            TargetSelectorUpdateState(
                robot_selector=lambda targets: nearest_target_selector(our_position, targets),
                plate_selector=lambda targets: nearest_target_selector(our_position, targets),
                robots=[robot.set_latest_update_timestamp(current_time)],
                plates=[plate.set_latest_update_timestamp(current_time)],
            )
        )

    # Then
    assert selector.plate_target is plate


def test__update__sticks_to_selected_robot_when_better_robot_appears():
    # Given
    steps = 1024
    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()

    our_position = Position[WorldFrame](4.0, 4.0, 4.0)

    worse_robot = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.0, 0.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    worse_plate = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.1, 0.1, 0.1]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    better_robot = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([3.0, 3.0, 3.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    better_plate = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([3.1, 3.1, 3.1]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    selector = TargetSelector(
        BeybladeIdentifier[FakeTrackedTarget](get_identifier_configuration()), max_radius=0.5
    )

    current_time = generator.next_timestamp()

    selector.update(
        TargetSelectorUpdateState(
            robot_selector=lambda targets: nearest_target_selector(our_position, targets),
            plate_selector=lambda targets: nearest_target_selector(our_position, targets),
            robots=[worse_robot.set_latest_update_timestamp(current_time)],
            plates=[worse_plate.set_latest_update_timestamp(current_time)],
        )
    )

    # Then
    assert selector.robot_target is worse_robot
    assert selector.plate_target is worse_plate

    for _ in range(steps):
        current_time = generator.next_timestamp()

        selector.update(
            TargetSelectorUpdateState(
                robot_selector=lambda targets: nearest_target_selector(our_position, targets),
                plate_selector=lambda targets: nearest_target_selector(our_position, targets),
                robots=[
                    worse_robot.set_latest_update_timestamp(current_time),
                    better_robot.set_latest_update_timestamp(current_time),
                ],
                plates=[
                    worse_plate.set_latest_update_timestamp(current_time),
                    better_plate.set_latest_update_timestamp(current_time),
                ],
            )
        )

        # Then
        assert selector.robot_target is worse_robot
        assert selector.plate_target is worse_plate

    selector.reselect()

    # Then
    assert selector.robot_target is better_robot
    assert selector.plate_target is better_plate
