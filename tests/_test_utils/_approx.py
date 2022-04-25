from typing import Any, Optional

from _pytest.python_api import ApproxBase
from pytest import approx as pytest_approx  # pyright: ignore[reportUnknownVariableType]


def approx(
    expected: Any, rel: Optional[float] = None, abs: Optional[float] = None, nan_ok: bool = False
) -> ApproxBase:
    """
    Typed alias for pytest.approx.
    """
    return pytest_approx(expected, rel=rel, abs=abs, nan_ok=nan_ok)
