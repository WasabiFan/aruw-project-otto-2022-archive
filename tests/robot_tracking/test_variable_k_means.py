from typing import List

from project_otto.frames import WorldFrame
from project_otto.robot_tracking import VariableKMeans
from project_otto.spatial import Position


def test__update__correct_centers():
    centers: List[Position[WorldFrame]] = [Position(1.0, 2.0, 3.0), Position(3.0, 2.0, 1.0)]
    vkm: VariableKMeans[WorldFrame] = VariableKMeans(
        age_limit=2, max_window_length=5, max_radius=0.01
    )
    vkm.update(centers)

    assert set(centers) == set(vkm.centers())


def test__update__correct_centers_after_aging():
    centers: List[Position[WorldFrame]] = [
        Position(1.0, 2.0, 3.0),
        Position(3.0, 2.0, 1.0),
        Position(-3.0, -2.0, -1.0),
    ]
    vkm: VariableKMeans[WorldFrame] = VariableKMeans(
        age_limit=3, max_window_length=5, max_radius=0.01
    )

    vkm.update(centers)
    vkm.update([centers[0]])
    vkm.update([centers[0]])
    vkm.update([centers[0]])

    assert set([centers[0]]) == set(vkm.centers())


def test__update__correct_centers_after_permutation():
    centers: List[Position[WorldFrame]] = [
        Position(1.0, 2.0, 3.0),
        Position(3.0, 2.0, 1.0),
        Position(-3.0, -2.0, -1.0),
    ]
    vkm: VariableKMeans[WorldFrame] = VariableKMeans(
        age_limit=3, max_window_length=5, max_radius=0.01
    )

    vkm.update([centers[0], centers[1], centers[2]])
    vkm.update([centers[2], centers[1], centers[0]])
    vkm.update([centers[1], centers[2], centers[0]])
    vkm.update([centers[0], centers[1], centers[2]])

    assert set(centers) == set(vkm.centers())


def test__update__correct_centers_after_permutation_and_translation():
    centers_0: List[Position[WorldFrame]] = [
        Position(1.0, 2.0, 3.0),
        Position(3.0, 2.0, 1.0),
        Position(-3.0, -2.0, -1.0),
    ]

    centers_1: List[Position[WorldFrame]] = [
        Position(1.0, 2.0, 3.5),
        Position(3.0, 2.0, 1.5),
        Position(-3.0, -2.0, -1.5),
    ]

    centers_2: List[Position[WorldFrame]] = [
        Position(1.0, 2.0, 3.25),
        Position(3.0, 2.0, 1.25),
        Position(-3.0, -2.0, -1.25),
    ]

    vkm: VariableKMeans[WorldFrame] = VariableKMeans(
        age_limit=3, max_window_length=5, max_radius=1.0
    )

    vkm.update([centers_0[0], centers_0[1], centers_0[2]])
    vkm.update([centers_0[2], centers_0[1], centers_0[0]])
    vkm.update([centers_1[1], centers_1[2], centers_1[0]])
    vkm.update([centers_1[0], centers_1[1], centers_1[2]])

    assert set(centers_2) == set(vkm.centers())


def test__update__correct_centers_after_update_saturation():
    centers_0: List[Position[WorldFrame]] = [
        Position(1.0, 2.0, 3.0),
        Position(3.0, 2.0, 1.0),
        Position(-3.0, -2.0, -1.0),
    ]

    centers_1: List[Position[WorldFrame]] = [
        Position(1.0, 2.0, 3.5),
        Position(3.0, 2.0, 1.5),
        Position(-3.0, -2.0, -1.5),
    ]

    vkm: VariableKMeans[WorldFrame] = VariableKMeans(
        age_limit=3, max_window_length=2, max_radius=1.0
    )

    vkm.update([centers_0[0], centers_0[1], centers_0[2]])
    vkm.update([centers_0[2], centers_0[1], centers_0[0]])
    vkm.update([centers_1[1], centers_1[2], centers_1[0]])
    vkm.update([centers_1[0], centers_1[1], centers_1[2]])

    assert set(centers_1) == set(vkm.centers())
