from typing import Set

from project_otto.geometry import Point, Rectangle
from project_otto.robomaster import TeamColor
from project_otto.spatial import Frame
from project_otto.target_detector import (
    DetectedTargetRegion,
    ImageDetectedTargetSet,
    TargetPruneConfiguration,
    _target_prune,
)


class F(Frame):
    """Frame for testing."""

    pass


def test__prune__test_target_classify_rect_size_is_fine():
    # Given
    topleftpoint = Point[int](20, 30)
    width = 20
    height = 30
    rect = Rectangle.from_point(topleftpoint, width, height)

    # Test 1: Test if color is red, rectangle size is fine
    target1color = TeamColor.RED
    testtarget1 = DetectedTargetRegion(1.0, target1color, rect)
    testtargets: Set[DetectedTargetRegion] = set([testtarget1])

    # When
    checkagainstbreadth = 20
    checkagainstlength = 30
    check_against_color = TeamColor.BLUE
    checkagainst = TargetPruneConfiguration(checkagainstbreadth, checkagainstlength)
    target = _target_prune.prune_invalid_targets(check_against_color, testtargets, checkagainst)

    # Then
    good_target: Set[DetectedTargetRegion] = set([testtarget1])
    assert target == ImageDetectedTargetSet(good_target)


def test__prune__test_target_classify_check_color():
    # Given
    topleftpoint = Point[int](20, 30)
    width = 20
    height = 30
    rect = Rectangle.from_point(topleftpoint, width, height)

    # Test 2: Test if color is blue, rectangle size is fine
    target2color = TeamColor.BLUE
    testtarget2 = DetectedTargetRegion(1.0, target2color, rect)
    testtargets: Set[DetectedTargetRegion] = set([testtarget2])

    # When
    checkagainstbreadth = 20
    checkagainstlength = 30
    checkagainst = TargetPruneConfiguration(checkagainstbreadth, checkagainstlength)
    check_against_color = TeamColor.BLUE
    target = _target_prune.prune_invalid_targets(check_against_color, testtargets, checkagainst)

    # Then
    good_target: Set[DetectedTargetRegion] = set()
    assert target == ImageDetectedTargetSet(good_target)


def test__prune__test_target_classify_check_small_rectangle():
    # Given
    topleftpoint = Point[int](20, 30)
    width = 1
    height = 1

    # Test 3: Test is color is red, rectangle size is too small
    rect_small = Rectangle.from_point(topleftpoint, width, height)
    target3color = TeamColor.RED
    testtarget3 = DetectedTargetRegion(1.0, target3color, rect_small)
    testtargets: Set[DetectedTargetRegion] = set([testtarget3])

    # When
    checkagainstbreadth = 20
    checkagainstlength = 30
    checkagainst = TargetPruneConfiguration(checkagainstbreadth, checkagainstlength)
    check_against_color = TeamColor.BLUE
    target = _target_prune.prune_invalid_targets(check_against_color, testtargets, checkagainst)

    # Then
    good_target: Set[DetectedTargetRegion] = set()
    assert target == ImageDetectedTargetSet(good_target)


def test__prune__test_target_classify_multiple_targets():
    # Given
    testtargets: Set[DetectedTargetRegion] = set()
    target_color = TeamColor.RED

    # Given target 1 (too small):
    topleftpoint1 = Point[int](35, 20)
    width1 = 3
    height1 = 2
    rect1 = Rectangle.from_point(topleftpoint1, width1, height1)
    testtarget1 = DetectedTargetRegion(1.0, target_color, rect1)

    # Given target 2 (Everything is fine):
    topleftpoint2 = Point[int](12, 30)
    width2 = 30
    height2 = 30
    rect2 = Rectangle.from_point(topleftpoint2, width2, height2)
    testtarget2 = DetectedTargetRegion(1.0, target_color, rect2)

    # Given target 3 (Incorrect color):
    topleftpoint3 = Point[int](1, 5)
    width3 = 33
    height3 = 43
    targetcolor3 = TeamColor.BLUE
    rect3 = Rectangle.from_point(topleftpoint3, width3, height3)
    testtarget3 = DetectedTargetRegion(1.0, targetcolor3, rect3)

    # Given target 4 (Everything is fine):
    topleftpoint4 = Point[int](3, 30)
    width4 = 45
    height4 = 35
    rect4 = Rectangle.from_point(topleftpoint4, width4, height4)
    testtarget4 = DetectedTargetRegion(1.0, target_color, rect4)

    testtargets.add(testtarget1)
    testtargets.add(testtarget2)
    testtargets.add(testtarget3)
    testtargets.add(testtarget4)

    # Test 4: Test is multiple targets and should filter couple of them

    # When
    checkagainstbreadth = 20
    checkagainstlength = 30
    checkagainst = TargetPruneConfiguration(checkagainstbreadth, checkagainstlength)
    check_against_color = TeamColor.BLUE
    target = _target_prune.prune_invalid_targets(check_against_color, testtargets, checkagainst)

    # Then
    good_target: Set[DetectedTargetRegion] = set([testtarget2, testtarget4])
    assert target == ImageDetectedTargetSet(good_target)
