from project_otto.frames import WorldFrame
from project_otto.robot_clustering import TargetGrouper, TimestampedPosition
from project_otto.spatial import MeasuredPosition, Position, Vector
from project_otto.target_tracker import TrackedTarget
from project_otto.timestamps import JetsonTimestamp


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

    @property
    def timestamped_position(self) -> TimestampedPosition:
        return TimestampedPosition(self._latest_update_timestamp, self._position)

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


def test__group_targets__splits_gt_max_radius():
    # Given
    targets = [
        FakeTrackedTarget.from_position(Position(1.0, 2.0, 3.0)),
        FakeTrackedTarget.from_position(Position(3.0, 2.0, 1.0)),
    ]

    grouper: TargetGrouper[FakeTrackedTarget] = TargetGrouper(min_radius=0.1, max_radius=1.0)

    # Then
    assert set(grouper.group_targets(targets)) == set([x.timestamped_position for x in targets])


def test__group_targets__splits_lt_min_radius():
    # Given
    targets = [
        FakeTrackedTarget.from_position(Position(1.0, 2.0, 3.0)),
        FakeTrackedTarget.from_position(Position(1.0, 2.01, 3.0)),
    ]

    grouper: TargetGrouper[FakeTrackedTarget] = TargetGrouper(min_radius=0.1, max_radius=1.0)

    # Then
    assert set(grouper.group_targets(targets)) == set([x.timestamped_position for x in targets])


def test__group_targets__means_satisfying_pair():
    # Given

    a: Position[WorldFrame] = Position(3.0, 2.0, 1.0)
    b: Position[WorldFrame] = Position(3.0, 2.0, 1.5)
    c: Position[WorldFrame] = Position(10.0, 20.0, 30.0)

    targets = [
        FakeTrackedTarget.from_position(a),
        FakeTrackedTarget.from_position(b),
        FakeTrackedTarget.from_position(c),
    ]

    grouper: TargetGrouper[FakeTrackedTarget] = TargetGrouper(min_radius=0.1, max_radius=1.0)

    # Then
    assert set(x.position for x in grouper.group_targets(targets)) == set([Position.mean(a, b), c])


def test__group_targets__means_only_one_satisfying_pair():
    # Given

    a: Position[WorldFrame] = Position(3.0, 2.0, 1.0)
    b: Position[WorldFrame] = Position(3.0, 2.0, 1.5)
    c: Position[WorldFrame] = Position(3.2, 2.0, 1.0)

    targets = [
        FakeTrackedTarget.from_position(a),
        FakeTrackedTarget.from_position(b),
        FakeTrackedTarget.from_position(c),
    ]

    grouper: TargetGrouper[FakeTrackedTarget] = TargetGrouper(min_radius=0.1, max_radius=1.0)

    # Then
    assert (
        set(x.position for x in grouper.group_targets(targets)) == set([Position.mean(a, b), c])
        or set(x.position for x in grouper.group_targets(targets)) == set([Position.mean(a, c), b])
        or set(x.position for x in grouper.group_targets(targets)) == set([Position.mean(b, c), a])
    )


def test__group_targets__means_two_satisfying_pairs():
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

    grouper: TargetGrouper[FakeTrackedTarget] = TargetGrouper(min_radius=0.1, max_radius=1.0)

    # Then
    assert set(x.position for x in grouper.group_targets(targets)) == set(
        [Position.mean(a, b), Position.mean(c, d)]
    )
