import math
import random
from typing import List

import numpy as np

from project_otto.frames import WorldFrame
from project_otto.robomaster import TeamColor
from project_otto.robot_tracking import RobotTracker, TargetGrouper, VariableKMeans
from project_otto.spatial import Position, Vector
from project_otto.target_detector import DetectedTargetPosition


def test__full_integration__finds_centers_two_spinning():
    # Given
    rand = random.Random(42)
    steps = 100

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

    center_tracker = RobotTracker(
        TargetGrouper[WorldFrame](min_radius=0.05, max_radius=1.0, enemy_color=TeamColor.BLUE),
        VariableKMeans(age_limit=3, max_window_length=100, max_radius=1.0),
    )

    for a_i, b0_i, b1_i in zip(a, b0, b1):
        targets = [
            DetectedTargetPosition(1.0, TeamColor.BLUE, a_i),
            DetectedTargetPosition(1.0, TeamColor.BLUE, b0_i),
            DetectedTargetPosition(1.0, TeamColor.BLUE, b1_i),
        ]

        rand.shuffle(targets)

        center_tracker.update(targets)

        # Then
        assert len(center_tracker.centers) == 2

    c0, c1 = center_tracker.centers

    assert (
        np.allclose(c0.as_tuple(), a_center.as_tuple())
        and np.allclose(c1.as_tuple(), b_center.as_tuple())
    ) or (
        np.allclose(c0.as_tuple(), b_center.as_tuple())
        and np.allclose(c1.as_tuple(), a_center.as_tuple())
    )
