import difflib
from typing import (
    Any,
    Callable,
    NoReturn,
    Sequence,
)
from simplibs.exception import ParamError
# Outers
from ....exceptions import SimplibsValidateError


def raise_unknown_parameter_names(
    decorator: str,
    func: Callable[..., Any],
    option: str,
    names: Sequence[str],
    known: Sequence[str],
) -> NoReturn:
    """Raise a ParamError when `check` / `overrides` names something that is not a parameter.

    Args:
        decorator: Name of the decorator that was configured
            ("validate_call" / "validate_dataclass").
        func: The decorated function (or the dataclass `__init__`) — used for the message.
        option: Which option holds the names: "check" or "overrides".
        names: The unknown names, in the order they were given.
        known: Every name that would have been accepted.

    Raises:
        ParamError: Always (also catchable as `SimplibsValidateError` and `ValueError`).
    """
    # 1. A close match turns a typo into a one-glance fix
    hints = tuple(
        f"Did you mean '{close[0]}' instead of '{name}'?"
        for name in names
        if (close := difflib.get_close_matches(name, known, n=1))
    )

    raise ParamError(
        error_name="DECORATOR_UNKNOWN_PARAMETER_ERROR",
        label=option,
        expected=f"Only names of parameters of {func.__qualname__}().",
        value=tuple(names),
        problem=(
            f"{func.__qualname__}() has no parameter {', '.join(repr(n) for n in names)}, "
            f"but {option!r} of {decorator}() names it.",
            "Such an entry would never run, so the value would pass unchecked.",
        ),
        how_to_fix=hints + (
            f"Parameters that can be named: {', '.join(known) or '(none)'}.",
            f"Remove the unknown name from '{option}'.",
        ),
        exception=(SimplibsValidateError, ValueError),
    )


_DESIGN_NOTES = """
# raise_unknown_parameter_names — Decorator Diagnostic Helper

## Purpose
Single point of failure for a name in `check` or `overrides` that the function
does not have. Raised at decoration time, so a typo (`check=("nmae",)`) shows up
at import instead of silently checking nothing.

## Why an Error and Not a Warning
A validator that quietly does nothing is the worst failure mode of a validation
library: the code reads as protected and is not. The price is that one shared
`overrides` dict can no longer be reused across functions that lack some of its
names; `override_rules(...)` per function covers that case.

## The Close Match
`difflib.get_close_matches` is part of the standard library and costs nothing
on the happy path (this runs only when raising).
"""
