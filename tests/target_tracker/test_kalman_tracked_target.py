import numpy as np

from project_otto.configuration.deserialization import load_yaml_from_file
from project_otto.frames import WorldFrame
from project_otto.robomaster import TeamColor
from project_otto.spatial import Position, Vector
from project_otto.target_tracker import KalmanTrackedTarget, TrackerConfiguration
from project_otto.timestamps import JetsonTimestamp


def test__init__approximately_accepts_init_position():
    # Given
    init_pos = Position(1, 1, 1, WorldFrame)
    init_time = JetsonTimestamp(1)
    config = load_yaml_from_file("tests/target_tracker/test_config.yaml", TrackerConfiguration)

    # When
    tracked_target = KalmanTrackedTarget(config, init_pos, init_time, TeamColor.BLUE)

    # Then
    # Compensation for float precision
    half_eps = np.finfo(np.float64).eps / 2
    assert tracked_target.latest_time_stamp == init_time
    assert tracked_target.latest_estimated_position == Position(
        1 - half_eps, 1 - half_eps, 1 - half_eps
    )


def test__extrapolate_position__first_extrapolation_yields_no_movement():
    # Given
    init_pos = Position(0, 0, 0, WorldFrame)
    init_time = JetsonTimestamp(0)
    config = load_yaml_from_file("tests/target_tracker/test_config.yaml", TrackerConfiguration)
    tracked_target = KalmanTrackedTarget(config, init_pos, init_time, TeamColor.BLUE)
    final_time = JetsonTimestamp(1)

    # When
    extrapolated_pos = tracked_target.extrapolate_position(final_time)

    # Then
    assert extrapolated_pos == Position(0, 0, 0, WorldFrame)


def test__update_from_new_position_measurement__first_update_deduces_and_accepts_velocity():
    # Given
    init_pos = Position(0, 0, 0, WorldFrame)
    init_time = JetsonTimestamp(0)
    config = load_yaml_from_file("tests/target_tracker/test_config.yaml", TrackerConfiguration)
    tracked_target = KalmanTrackedTarget(config, init_pos, init_time, TeamColor.BLUE)
    new_pos = Position(1, 0, 0, WorldFrame)
    new_time = JetsonTimestamp(1)

    # When
    tracked_target.update_from_new_position_measurement(new_pos, new_time)

    # Then
    # Compensation for float precision
    half_eps = np.finfo(np.float64).eps / 2
    assert tracked_target.latest_estimated_position == Position(1 - half_eps, 0, 0, WorldFrame)
    assert tracked_target.latest_estimated_velocity == Vector(1 - half_eps, 0, 0, WorldFrame)
