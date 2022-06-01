from dataclasses import dataclass
from typing import Generic, TypeVar

import numpy as np

from ._frame import Frame
from ._linear_uncertainty import LinearUncertainty
from ._position import Position

InFrame = TypeVar("InFrame", bound="Frame")


@dataclass(frozen=True)
class MeasuredPosition(Generic[InFrame]):
    """
    A Position paired with a LinearUncertainty, representing the (co)variance of the position.
    """

    position: Position[InFrame]
    uncertainty: LinearUncertainty[InFrame]

    @staticmethod
    def mean(
        a: "MeasuredPosition[InFrame]", b: "MeasuredPosition[InFrame]"
    ) -> "MeasuredPosition[InFrame]":
        """
        Computes the weighted average of two positions based on their uncertainties.
        """
        # Derived from KF equations
        cov_sum_inv = np.linalg.inv(a.uncertainty.covariance + b.uncertainty.covariance)
        position: Position[InFrame] = Position.from_values(
            cov_sum_inv
            @ (
                b.uncertainty.covariance @ a.position.as_array()
                + a.uncertainty.covariance @ b.position.as_array()
            )
        )
        uncertainty: LinearUncertainty[InFrame] = LinearUncertainty(
            a.uncertainty.covariance @ b.uncertainty.covariance @ cov_sum_inv
        )

        return MeasuredPosition(position, uncertainty)
