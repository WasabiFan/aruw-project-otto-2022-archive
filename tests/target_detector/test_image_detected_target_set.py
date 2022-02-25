from typing import List

from project_otto.geometry import IntRectangle
from project_otto.robomaster import TeamColor
from project_otto.target_detector import DetectedTargetRegion, ImageDetectedTargetSet


def test__non_max_suppressed__suppresses_non_max():
    # Given
    color = TeamColor.BLUE
    region = IntRectangle(10, 100, 100, 250)
    iou_threshold = 0.5
    detections: List[DetectedTargetRegion] = [
        DetectedTargetRegion(0.1, color, region),
        DetectedTargetRegion(0.5, color, region),
        DetectedTargetRegion(0.8, color, region),
    ]
    target_set = ImageDetectedTargetSet(set(detections))

    # When
    non_max_suppressed_set = target_set.non_max_suppressed(iou_threshold=iou_threshold).plates

    # Then
    assert non_max_suppressed_set == set([DetectedTargetRegion(0.8, color, region)])


def test__non_max_suppressed__only_suppresses_non_max_for_iou_over_threshold():
    # Given
    color = TeamColor.BLUE
    region_0 = IntRectangle(10, 100, 100, 250)
    region_1 = IntRectangle(400, 500, 500, 600)
    iou_threshold = 0.5
    detections: List[DetectedTargetRegion] = [
        DetectedTargetRegion(0.1, color, region_0),
        DetectedTargetRegion(0.5, color, region_0),
        DetectedTargetRegion(0.8, color, region_1),
    ]
    target_set = ImageDetectedTargetSet(set(detections))

    # When
    non_max_suppressed_set = target_set.non_max_suppressed(iou_threshold=iou_threshold).plates

    # Then
    assert non_max_suppressed_set == set(
        [DetectedTargetRegion(0.5, color, region_0), DetectedTargetRegion(0.8, color, region_1)]
    )


def test__non_max_suppressed__does_not_suppress_disjoint():
    # Given
    color = TeamColor.BLUE
    region_0 = IntRectangle(10, 100, 100, 250)
    region_1 = IntRectangle(400, 500, 500, 600)
    region_2 = IntRectangle(500, 600, 600, 700)

    iou_threshold = 0.5
    detections: List[DetectedTargetRegion] = [
        DetectedTargetRegion(0.1, color, region_0),
        DetectedTargetRegion(0.5, color, region_1),
        DetectedTargetRegion(0.8, color, region_2),
    ]
    target_set = ImageDetectedTargetSet(set(detections))

    # When
    non_max_suppressed_set = target_set.non_max_suppressed(iou_threshold=iou_threshold).plates

    # Then
    assert non_max_suppressed_set == set(detections)
