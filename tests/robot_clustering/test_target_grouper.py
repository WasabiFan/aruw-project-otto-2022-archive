from project_otto.frames import WorldFrame
from project_otto.robot_clustering import (
    ObserverState,
    PlateOrbitBuilder,
    TargetGrouper,
    TimestampedPlateOrbit,
)
from project_otto.spatial import MeasuredPosition, Position, Vector
from project_otto.target_tracker import TrackedTarget
from project_otto.timestamps import JetsonTimestamp

RADIUS_PRIOR = 0.3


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

    def timestamped_orbit(self, builder: PlateOrbitBuilder[WorldFrame]) -> TimestampedPlateOrbit:
        return TimestampedPlateOrbit(
            self._latest_update_timestamp, builder.from_one_plate(self._position)
        )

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

    @classmethod
    def from_position(cls, position: Position[WorldFrame]) -> "FakeTrackedTarget":
        zero_velocity: Vector[WorldFrame] = Vector(0.0, 0.0, 0.0)
        return cls(JetsonTimestamp(0), 0, position, zero_velocity)

    def update_from_new_position_measurement(
        self, measurement: MeasuredPosition[WorldFrame], timestamp: JetsonTimestamp
    ):
        super(FakeTrackedTarget, self).update_from_new_position_measurement(measurement, timestamp)

    def update_from_extrapolation(self, timestamp: JetsonTimestamp):
        raise NotImplementedError

    def extrapolate_position(self, timestamp: JetsonTimestamp) -> Position[WorldFrame]:
        raise NotImplementedError


def get_observer_state() -> ObserverState[WorldFrame]:
    return ObserverState(Position[WorldFrame].of_origin())


def get_target_grouper() -> TargetGrouper[FakeTrackedTarget]:
    return TargetGrouper[FakeTrackedTarget](RADIUS_PRIOR, radius_range=(0.1, 1.0))


def get_orbit_builder() -> PlateOrbitBuilder[WorldFrame]:
    return PlateOrbitBuilder(get_observer_state(), radius_prior=RADIUS_PRIOR)


def test__group_targets__splits_gt_max_radius():
    # Given
    targets = [
        FakeTrackedTarget.from_position(Position(1.0, 2.0, 3.0)),
        FakeTrackedTarget.from_position(Position(3.0, 2.0, 1.0)),
    ]

    builder = get_orbit_builder()
    grouper = get_target_grouper()

    # Then
    assert set(grouper.group_targets(get_observer_state(), targets)) == set(
        [x.timestamped_orbit(builder) for x in targets]
    )


def test__group_targets__splits_lt_min_radius():
    # Given
    targets = [
        FakeTrackedTarget.from_position(Position(1.0, 2.0, 3.0)),
        FakeTrackedTarget.from_position(Position(1.0, 2.01, 3.0)),
    ]

    builder = get_orbit_builder()
    grouper = get_target_grouper()

    # Then
    assert set(grouper.group_targets(get_observer_state(), targets)) == set(
        [x.timestamped_orbit(builder) for x in targets]
    )


def test__group_targets__joins_satisfying_pair():
    # Given

    a: Position[WorldFrame] = Position(3.0, 2.0, 1.0)
    b: Position[WorldFrame] = Position(3.0, 2.0, 1.5)
    c: Position[WorldFrame] = Position(10.0, 20.0, 30.0)

    targets = [
        FakeTrackedTarget.from_position(a),
        FakeTrackedTarget.from_position(b),
        FakeTrackedTarget.from_position(c),
    ]

    builder = get_orbit_builder()
    grouper = get_target_grouper()

    # Then
    assert set(x.orbit for x in grouper.group_targets(get_observer_state(), targets)) == set(
        [builder.from_two_plates(a, b), builder.from_one_plate(c)]
    )


def test__group_targets__joins_only_one_satisfying_pair():
    # Given

    a: Position[WorldFrame] = Position(3.0, 2.0, 1.0)
    b: Position[WorldFrame] = Position(3.0, 2.0, 1.5)
    c: Position[WorldFrame] = Position(3.2, 2.0, 1.0)

    targets = [
        FakeTrackedTarget.from_position(a),
        FakeTrackedTarget.from_position(b),
        FakeTrackedTarget.from_position(c),
    ]

    observer = get_observer_state()
    builder = get_orbit_builder()
    grouper = get_target_grouper()

    # Then
    assert (
        set(x.orbit for x in grouper.group_targets(observer, targets))
        == set([builder.from_two_plates(a, b), builder.from_one_plate(c)])
        or set(x.orbit for x in grouper.group_targets(observer, targets))
        == set([builder.from_two_plates(a, c), builder.from_one_plate(b)])
        or set(x.orbit for x in grouper.group_targets(observer, targets))
        == set([builder.from_two_plates(b, c), builder.from_one_plate(a)])
    )


def test__group_targets__joins_two_satisfying_pairs():
    # Given

    a: Position[WorldFrame] = Position(3.0, 2.0, 1.0)
    b: Position[WorldFrame] = Position(3.0, 2.0, 1.5)
    c: Position[WorldFrame] = Position(10.2, 2.0, 1.0)
    d: Position[WorldFrame] = Position(10.6, 2.0, 1.0)

    targets = [
        FakeTrackedTarget.from_position(a),
        FakeTrackedTarget.from_position(b),
        FakeTrackedTarget.from_position(c),
        FakeTrackedTarget.from_position(d),
    ]

    builder = get_orbit_builder()
    grouper = get_target_grouper()
    # Then
    assert set(x.orbit for x in grouper.group_targets(get_observer_state(), targets)) == set(
        [builder.from_two_plates(a, b), builder.from_two_plates(c, d)]
    )
