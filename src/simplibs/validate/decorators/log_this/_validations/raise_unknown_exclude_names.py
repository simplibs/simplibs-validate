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


def raise_unknown_exclude_names(
    func: Callable[..., Any],
    names: Sequence[str],
    known: Sequence[str],
) -> NoReturn:
    """Raise a ParamError when `exclude` names something the function does not have.

    Args:
        func: The decorated function — used for the message.
        names: The unknown names, in the order they were given.
        known: The parameter names of the function.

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
        error_name="LOG_THIS_UNKNOWN_EXCLUDE_NAME_ERROR",
        label="exclude",
        expected=f"Only names of parameters of {func.__qualname__}().",
        value=tuple(names),
        problem=(
            f"{func.__qualname__}() has no parameter {', '.join(repr(n) for n in names)}, "
            "but 'exclude' of log_this() names it.",
            "A misspelled name masks nothing, so the secret would be written to the log in plain text.",
        ),
        how_to_fix=hints + (
            f"Parameters that can be masked: {', '.join(known) or '(none)'}.",
            "Remove the unknown name from 'exclude'.",
        ),
        exception=(SimplibsValidateError, ValueError),
    )


_DESIGN_NOTES = """
# raise_unknown_exclude_names — log_this Diagnostic Helper

## Purpose
Single point of failure for an `exclude` name that is not a parameter. Of all the
silent-typo cases in this package this is the one with a security flavour: the option
exists to keep secrets out of a log, and `exclude=("pasword",)` kept nothing out while
looking correct. Raised when `log_this` is applied.

## Only for Functions Without `**kwargs`
A function that takes `**kwargs` may legitimately receive a keyword the signature does
not list (`login(password=...)`), and `exclude` masks such keys inside the dict (see
format_bound_arguments). There an unknown name cannot be called a mistake, so
verify_exclude does not raise.
"""
