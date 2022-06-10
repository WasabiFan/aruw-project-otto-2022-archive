from project_otto.beyblade_identification import BeybladeIdentifier, BeybladeIdentifierConfiguration
from project_otto.frames import WorldFrame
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

    def set_velocity(self, velocity: Vector[WorldFrame]) -> "FakeTrackedTarget":
        self._velocity = velocity
        return self

    def update_from_new_position_measurement(
        self, measurement: MeasuredPosition[WorldFrame], timestamp: JetsonTimestamp
    ):
        super(FakeTrackedTarget, self).update_from_new_position_measurement(measurement, timestamp)

    def update_from_extrapolation(self, timestamp: JetsonTimestamp):
        raise NotImplementedError

    def extrapolate_position(self, timestamp: JetsonTimestamp) -> Position[WorldFrame]:
        raise NotImplementedError


def get_configuration() -> BeybladeIdentifierConfiguration:
    return BeybladeIdentifierConfiguration(
        max_radius=1.0,
        pulse_indicator_target_radius=0.1,
        pulse_interpolation_coefficient=0.85,
        pulse_interval_prior=Duration.from_seconds(0.35),
        pulse_duration_prior=Duration.from_seconds(0.1),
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


def test__is_robot_beyblading__no_robots_and_plates():
    # Given
    steps = 1024

    generator = one_second_interval_jetson_timestamp_generator()

    robot = FakeTrackedTarget(
        generator.next_timestamp(),
        instance_id=0,
        position=Position.from_values([0.0, 0.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    identifier: BeybladeIdentifier[FakeTrackedTarget] = BeybladeIdentifier(
        config=get_configuration()
    )

    # When

    for _ in range(steps):
        identifier.update([], [])

    # Then

    assert not identifier.is_robot_beyblading(robot)
    assert identifier.pulse_estimator_for(robot) is None


def test__is_robot_beyblading__no_robots():
    # Given
    steps = 1024

    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()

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

    identifier: BeybladeIdentifier[FakeTrackedTarget] = BeybladeIdentifier(
        config=get_configuration()
    )

    # When

    for _ in range(steps):
        identifier.update([], [plate.set_latest_update_timestamp(generator.next_timestamp())])

    # Then

    assert not identifier.is_robot_beyblading(robot)
    assert identifier.pulse_estimator_for(robot) is None


def test__is_robot_beyblading__no_plates():
    # Given
    steps = 1024

    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()

    robot = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.0, 0.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    identifier: BeybladeIdentifier[FakeTrackedTarget] = BeybladeIdentifier(
        config=get_configuration()
    )

    # When

    for _ in range(steps):
        identifier.update([robot.set_latest_update_timestamp(generator.next_timestamp())], [])

    # Then

    assert not identifier.is_robot_beyblading(robot)
    assert identifier.pulse_estimator_for(robot) is None


def test__is_robot_beyblading__one_robot_beyblading():
    # Given
    steps = 1024

    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()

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

    identifier: BeybladeIdentifier[FakeTrackedTarget] = BeybladeIdentifier(
        config=get_configuration()
    )

    # When

    for _ in range(steps):
        current_time = generator.next_timestamp()
        identifier.update(
            [robot.set_latest_update_timestamp(current_time)],
            [plate.set_latest_update_timestamp(current_time)],
        )

    # Then

    assert identifier.is_robot_beyblading(robot)
    assert identifier.pulse_estimator_for(robot) is not None


def test__is_robot_beyblading__one_robot_not_beyblading_unassociated_plate():
    # Given
    steps = 1024

    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()

    robot = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.0, 0.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )
    plate = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([get_configuration().max_radius, 0.1, 0.1]),
        velocity=Vector.from_values([2.0, 1.0, 0.0]),
    )

    identifier: BeybladeIdentifier[FakeTrackedTarget] = BeybladeIdentifier(
        config=get_configuration()
    )

    # When

    for _ in range(steps):
        current_time = generator.next_timestamp()
        identifier.update(
            [robot.set_latest_update_timestamp(current_time)],
            [plate.set_latest_update_timestamp(current_time)],
        )

    # Then

    assert not identifier.is_robot_beyblading(robot)
    assert identifier.pulse_estimator_for(robot) is None


def test__is_robot_beyblading__one_robot_not_beyblading_plate_relative_velocity_below_threshold():
    # Given
    steps = 1024

    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()

    robot = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.0, 0.0, 0.0]),
        velocity=Vector.from_values([2.0, 1.0, 0.1]),
    )
    plate = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.1, 0.1, 0.1]),
        velocity=Vector.from_values([2.0, 1.0, 0.0]),
    )

    identifier: BeybladeIdentifier[FakeTrackedTarget] = BeybladeIdentifier(
        config=get_configuration()
    )

    # When

    for _ in range(steps):
        current_time = generator.next_timestamp()
        identifier.update(
            [robot.set_latest_update_timestamp(current_time)],
            [plate.set_latest_update_timestamp(current_time)],
        )

    # Then

    assert not identifier.is_robot_beyblading(robot)
    assert identifier.pulse_estimator_for(robot) is None


def test__is_robot_beyblading__one_robot_not_beyblading_starts_beyblading():
    # Given
    steps = 1024

    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()

    velocity_before = Vector.from_values([2.0, 1.0, 0.1])
    velocity_after = Vector.from_values([0.0, 0.0, 0.0])

    robot = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.0, 0.0, 0.0]),
        velocity=velocity_before,
    )

    plate = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.1, 0.1, 0.1]),
        velocity=velocity_before,
    )

    identifier: BeybladeIdentifier[FakeTrackedTarget] = BeybladeIdentifier(
        config=get_configuration()
    )

    # When

    for _ in range(steps):
        current_time = generator.next_timestamp()
        identifier.update(
            [robot.set_latest_update_timestamp(current_time)],
            [plate.set_latest_update_timestamp(current_time)],
        )
    # Then

    assert not identifier.is_robot_beyblading(robot)
    assert identifier.pulse_estimator_for(robot) is None

    robot = robot.set_velocity(velocity_after)

    for _ in range(steps):
        current_time = generator.next_timestamp()
        identifier.update(
            [robot.set_latest_update_timestamp(current_time)],
            [plate.set_latest_update_timestamp(current_time)],
        )
    # Then

    assert identifier.is_robot_beyblading(robot)
    assert identifier.pulse_estimator_for(robot) is not None


def test__is_robot_beyblading__one_robot_beyblading_stops_beyblading():
    # Given
    steps = 1024

    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()

    velocity_before = Vector.from_values([0.0, 0.0, 0.0])
    velocity_after = Vector.from_values([2.0, 1.0, 0.1])

    robot = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.0, 0.0, 0.0]),
        velocity=velocity_before,
    )

    plate = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.1, 0.1, 0.1]),
        velocity=velocity_after,
    )

    identifier: BeybladeIdentifier[FakeTrackedTarget] = BeybladeIdentifier(
        config=get_configuration()
    )

    # When

    for _ in range(steps):
        current_time = generator.next_timestamp()
        identifier.update(
            [robot.set_latest_update_timestamp(current_time)],
            [plate.set_latest_update_timestamp(current_time)],
        )

    # Then

    assert identifier.is_robot_beyblading(robot)
    assert identifier.pulse_estimator_for(robot) is not None

    # When

    robot = robot.set_velocity(velocity_after)

    for _ in range(steps):
        current_time = generator.next_timestamp()
        identifier.update(
            [robot.set_latest_update_timestamp(current_time)],
            [plate.set_latest_update_timestamp(current_time)],
        )
    # Then

    assert not identifier.is_robot_beyblading(robot)
    assert identifier.pulse_estimator_for(robot) is None


def test__is_robot_beyblading__multiple_robots_two_robots_beyblading():
    # Given
    steps = 1024

    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()

    robot_0 = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.0, 0.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    plate_0 = FakeTrackedTarget(
        initial_time,
        instance_id=1,
        position=Position.from_values([0.1, 0.1, 0.1]),
        velocity=Vector.from_values([2.0, 1.0, 0.0]),
    )

    robot_1 = FakeTrackedTarget(
        initial_time,
        instance_id=7,
        position=Position.from_values([3.0, 3.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    plate_1 = FakeTrackedTarget(
        initial_time,
        instance_id=5,
        position=Position.from_values([3.1, 3.1, 0.1]),
        velocity=Vector.from_values([2.0, 1.0, 0.0]),
    )

    identifier: BeybladeIdentifier[FakeTrackedTarget] = BeybladeIdentifier(
        config=get_configuration()
    )

    # When

    for _ in range(steps):
        current_time = generator.next_timestamp()
        identifier.update(
            [
                robot_0.set_latest_update_timestamp(current_time),
                robot_1.set_latest_update_timestamp(current_time),
            ],
            [
                plate_0.set_latest_update_timestamp(current_time),
                plate_1.set_latest_update_timestamp(current_time),
            ],
        )

    # Then

    assert identifier.is_robot_beyblading(robot_0)
    assert identifier.is_robot_beyblading(robot_1)
    assert identifier.pulse_estimator_for(robot_0) is not None
    assert identifier.pulse_estimator_for(robot_1) is not None


def test__is_robot_beyblading__multiple_robots_one_robot_beyblading_and_one_not_beyblading():
    # Given
    steps = 1024

    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()

    robot_0 = FakeTrackedTarget(
        initial_time,
        instance_id=1,
        position=Position.from_values([0.0, 0.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    plate_0 = FakeTrackedTarget(
        initial_time,
        instance_id=3,
        position=Position.from_values([0.1, 0.1, 0.1]),
        velocity=Vector.from_values([2.0, 1.0, 0.0]),
    )

    robot_1 = FakeTrackedTarget(
        initial_time,
        instance_id=5,
        position=Position.from_values([3.0, 3.0, 0.0]),
        velocity=Vector.from_values([2.2, 1.1, 1.0]),
    )

    plate_1 = FakeTrackedTarget(
        initial_time,
        instance_id=7,
        position=Position.from_values([3.1, 3.1, 0.1]),
        velocity=Vector.from_values([2.0, 1.0, 1.1]),
    )

    identifier: BeybladeIdentifier[FakeTrackedTarget] = BeybladeIdentifier(
        config=get_configuration()
    )

    # When

    for _ in range(steps):
        current_time = generator.next_timestamp()
        identifier.update(
            [
                robot_0.set_latest_update_timestamp(current_time),
                robot_1.set_latest_update_timestamp(current_time),
            ],
            [
                plate_0.set_latest_update_timestamp(current_time),
                plate_1.set_latest_update_timestamp(current_time),
            ],
        )

    # Then

    assert identifier.is_robot_beyblading(robot_0)
    assert not identifier.is_robot_beyblading(robot_1)
    assert identifier.pulse_estimator_for(robot_0) is not None
    assert identifier.pulse_estimator_for(robot_1) is None


def test__is_robot_beyblading__multiple_robots_two_robots_beyblading_then_one_stops():
    # Given
    steps = 1024

    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()

    robot_0 = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.0, 0.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    plate_0 = FakeTrackedTarget(
        initial_time,
        instance_id=1,
        position=Position.from_values([0.1, 0.1, 0.1]),
        velocity=Vector.from_values([2.0, 1.0, 0.0]),
    )

    robot_1 = FakeTrackedTarget(
        initial_time,
        instance_id=7,
        position=Position.from_values([3.0, 3.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    plate_1_before = FakeTrackedTarget(
        initial_time,
        instance_id=5,
        position=Position.from_values([3.1, 3.1, 0.1]),
        velocity=Vector.from_values([2.0, 1.0, 0.0]),
    )

    plate_1_after = FakeTrackedTarget(
        initial_time,
        instance_id=5,
        position=Position.from_values([3.1, 3.1, 0.1]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    identifier: BeybladeIdentifier[FakeTrackedTarget] = BeybladeIdentifier(
        config=get_configuration()
    )

    # When

    for _ in range(steps):
        current_time = generator.next_timestamp()
        identifier.update(
            [
                robot_0.set_latest_update_timestamp(current_time),
                robot_1.set_latest_update_timestamp(current_time),
            ],
            [
                plate_0.set_latest_update_timestamp(current_time),
                plate_1_before.set_latest_update_timestamp(current_time),
            ],
        )

    # Then

    assert identifier.is_robot_beyblading(robot_0)
    assert identifier.is_robot_beyblading(robot_1)
    assert identifier.pulse_estimator_for(robot_0) is not None
    assert identifier.pulse_estimator_for(robot_1) is not None

    # When

    for _ in range(steps):
        current_time = generator.next_timestamp()
        identifier.update(
            [
                robot_0.set_latest_update_timestamp(current_time),
                robot_1.set_latest_update_timestamp(current_time),
            ],
            [
                plate_0.set_latest_update_timestamp(current_time),
                plate_1_after.set_latest_update_timestamp(current_time),
            ],
        )

    # Then

    assert identifier.is_robot_beyblading(robot_0)
    assert not identifier.is_robot_beyblading(robot_1)
    assert identifier.pulse_estimator_for(robot_0) is not None
    assert identifier.pulse_estimator_for(robot_1) is None


def test__is_robot_beyblading__multiple_robots_two_robots_not_beyblading_then_one_starts():
    # Given
    steps = 1024

    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()

    robot_0 = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.0, 0.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    plate_0 = FakeTrackedTarget(
        initial_time,
        instance_id=1,
        position=Position.from_values([0.1, 0.1, 0.1]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    robot_1 = FakeTrackedTarget(
        initial_time,
        instance_id=7,
        position=Position.from_values([3.0, 3.0, 0.0]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    plate_1_before = FakeTrackedTarget(
        initial_time,
        instance_id=5,
        position=Position.from_values([3.1, 3.1, 0.1]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )

    plate_1_after = FakeTrackedTarget(
        initial_time,
        instance_id=5,
        position=Position.from_values([3.1, 3.1, 0.1]),
        velocity=Vector.from_values([1.0, 2.0, 1.0]),
    )

    identifier: BeybladeIdentifier[FakeTrackedTarget] = BeybladeIdentifier(
        config=get_configuration()
    )

    # When

    for _ in range(steps):
        current_time = generator.next_timestamp()
        identifier.update(
            [
                robot_0.set_latest_update_timestamp(current_time),
                robot_1.set_latest_update_timestamp(current_time),
            ],
            [
                plate_0.set_latest_update_timestamp(current_time),
                plate_1_before.set_latest_update_timestamp(current_time),
            ],
        )

    # Then

    assert not identifier.is_robot_beyblading(robot_0)
    assert not identifier.is_robot_beyblading(robot_1)
    assert identifier.pulse_estimator_for(robot_0) is None
    assert identifier.pulse_estimator_for(robot_1) is None

    # When

    for _ in range(steps):
        current_time = generator.next_timestamp()
        identifier.update(
            [
                robot_0.set_latest_update_timestamp(current_time),
                robot_1.set_latest_update_timestamp(current_time),
            ],
            [
                plate_0.set_latest_update_timestamp(current_time),
                plate_1_after.set_latest_update_timestamp(current_time),
            ],
        )

    # Then

    assert not identifier.is_robot_beyblading(robot_0)
    assert identifier.is_robot_beyblading(robot_1)
    assert identifier.pulse_estimator_for(robot_0) is None
    assert identifier.pulse_estimator_for(robot_1) is not None


def test__is_robot_beyblading__accepts_one_robot_beyblading_lt_indicator_z_rejection_threshold():
    # Given
    margin = 0.01
    steps = 1024

    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()
    config = get_configuration()
    below_z_threshold = config.indicator_z_rejection_threshold - margin

    robot = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.0, 0.0, below_z_threshold]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )
    plate = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.1, 0.1, below_z_threshold]),
        velocity=Vector.from_values([2.0, 1.0, 0.0]),
    )

    identifier: BeybladeIdentifier[FakeTrackedTarget] = BeybladeIdentifier(config=config)

    # When

    for _ in range(steps):
        current_time = generator.next_timestamp()
        identifier.update(
            [robot.set_latest_update_timestamp(current_time)],
            [plate.set_latest_update_timestamp(current_time)],
        )

    # Then

    assert identifier.is_robot_beyblading(robot)
    assert identifier.pulse_estimator_for(robot) is not None


def test__is_robot_beyblading__rejects_one_robot_beyblading_gt_indicator_z_rejection_threshold():
    # Given
    margin = 0.01
    steps = 1024

    generator = one_second_interval_jetson_timestamp_generator()
    initial_time = generator.next_timestamp()
    config = get_configuration()
    above_z_threshold = config.indicator_z_rejection_threshold + margin

    robot = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.0, 0.0, above_z_threshold]),
        velocity=Vector.from_values([0.0, 0.0, 0.0]),
    )
    plate = FakeTrackedTarget(
        initial_time,
        instance_id=0,
        position=Position.from_values([0.1, 0.1, above_z_threshold]),
        velocity=Vector.from_values([2.0, 1.0, 0.0]),
    )

    identifier: BeybladeIdentifier[FakeTrackedTarget] = BeybladeIdentifier(config=config)

    # When

    for _ in range(steps):
        current_time = generator.next_timestamp()
        identifier.update(
            [robot.set_latest_update_timestamp(current_time)],
            [plate.set_latest_update_timestamp(current_time)],
        )

    # Then

    assert not identifier.is_robot_beyblading(robot)
    assert identifier.pulse_estimator_for(robot) is None
