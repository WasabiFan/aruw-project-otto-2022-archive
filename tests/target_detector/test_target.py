from typing import Set

from project_otto.geometry.rectangle import Rectangle
from project_otto.robomaster import TeamColor
from project_otto.target_detector._target import DetectedTargetRegion


def test__target_class__can_be_added_to_set():
    """
    Sets require the input to be hashable. This test validates that :py:class:`DetectedTargetRegion`
    is hashable.
    """

    # Given
    target = DetectedTargetRegion(1.0, TeamColor.RED, Rectangle(0, 0, 1, 1))

    # When
    target_set: Set[DetectedTargetRegion] = set()
    target_set.add(target)

    # Then
    assert target in target_set
