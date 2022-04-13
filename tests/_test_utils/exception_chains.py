from typing import List, Optional, Tuple


def unroll_cause_chain(exception: Optional[BaseException]) -> List[BaseException]:
    """
    Returns a list of the "origin" exceptions that caused the given exception.

    "origin" exeptions are set via the "raise ... from e" syntax. The first element in the list is
    the given parameter, and they continue from most generic (most recent) to most specific
    (oldest).
    """
    return [exception, *unroll_cause_chain(exception.__cause__)] if exception is not None else []


def assert_cause_chain_equals(exception: Exception, expected_chain: List[Tuple[type, str]]):
    """
    Asserts that the result of :func:`unroll_cause_chain` for this exception equals the given list.

    Raises an AssertionError if not.
    """
    actual_chain = unroll_cause_chain(exception)

    actuals = [(type(exc), str(exc)) for exc in actual_chain]
    assert actuals == expected_chain
