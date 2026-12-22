from typing import (
    Any,
    Callable,
    NoReturn,
    Sequence,
)
from simplibs.exception import ParamError
# Outers
from ....exceptions import SimplibsValidateError


def raise_override_excluded_by_check(
    decorator: str,
    func: Callable[..., Any],
    names: Sequence[str],
) -> NoReturn:
    """Raise a ParamError when an override belongs to a parameter that `check` leaves out.

    Args:
        decorator: Name of the decorator that was configured
            ("validate_call" / "validate_dataclass").
        func: The decorated function (or the dataclass `__init__`) — used for the message.
        names: The parameters that have an override but are missing from `check`.

    Raises:
        ParamError: Always (also catchable as `SimplibsValidateError` and `ValueError`).
    """
    listed = ", ".join(repr(n) for n in names)

    # 1. Raise the card
    raise ParamError(
        error_name="DECORATOR_OVERRIDE_EXCLUDED_ERROR",
        label="overrides",
        expected="Overrides only for parameters that are also listed in 'check'.",
        value=tuple(names),
        problem=(
            f"{decorator}() has overrides for {listed} of {func.__qualname__}(), "
            "but 'check' does not list them.",
            "The override of a parameter that is not checked would never run.",
        ),
        how_to_fix=(
            f"Add {listed} to 'check'.",
            "Remove the override, or drop 'check' to validate every parameter.",
        ),
        exception=(SimplibsValidateError, ValueError),
    )


_DESIGN_NOTES = """
# raise_override_excluded_by_check — Decorator Diagnostic Helper

## Purpose
Single point of failure for `check=("a",), overrides={"b": rule}`: `check` filters
parameter `b` out before its override is ever looked at, so the rule would be
dead code. Raised at decoration time for the same reason as
raise_unknown_parameter_names — the decorator reads as protecting `b` and does not.
"""
