import pytest

from project_otto.target_selection import FireRate


@pytest.mark.parametrize(
    "score, threshold_score, expected_fire_rate",
    [
        (0, 100, FireRate.HIGH),
        (33, 100, FireRate.HIGH),
        (34, 100, FireRate.MEDIUM),
        (66, 100, FireRate.MEDIUM),
        (101, 100, FireRate.LOW),
    ],
)
def test__fire_rate__score_to_fire_rate(
    score: float, threshold_score: float, expected_fire_rate: FireRate
):
    assert FireRate.score_to_fire_rate(score, threshold_score) == expected_fire_rate
