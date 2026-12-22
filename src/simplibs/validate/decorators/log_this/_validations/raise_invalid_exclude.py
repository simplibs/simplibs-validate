from typing import Any, NoReturn
from simplibs.exception import ParamError
# Outers
from ....exceptions import SimplibsValidateError


def raise_invalid_exclude(
    exclude: Any
) -> NoReturn:
    """Raise a ParamError when log_this receives an `exclude` that is not a collection of names.

    Args:
        exclude: The rejected value.

    Raises:
        ParamError: Always (also catchable as `SimplibsValidateError` and `TypeError`).
    """

    # 1. Raise the card
    raise ParamError(
        error_name="LOG_THIS_INVALID_EXCLUDE_ERROR",
        label="exclude",
        expected="A tuple (or list) of parameter names, e.g. exclude=('password',).",
        value=exclude,
        problem=(
            f"Option 'exclude={exclude!r}' of log_this() is not a collection of names.",
            "A single string would be searched as a text, so exclude='password' would also mask a parameter called 'word'.",
        ),
        how_to_fix=(
            "Pass a tuple of strings: exclude=('password',).",
            "Pass exclude=() to mask nothing.",
        ),
        exception=(SimplibsValidateError, TypeError),
    )


_DESIGN_NOTES = """
# raise_invalid_exclude — log_this Diagnostic Helper

## Purpose
Single point of failure for an `exclude` of the wrong shape. A plain string is the case
that matters: the masking test is `name in exclude`, which on a string is a *substring*
test, so one wrongly written option masked unrelated parameters and, worse for a
mask, could be written so that it hid nothing it was meant to. Raised when `log_this`
is applied, so the mistake surfaces at import time.

## Accepted Shapes
tuple, list, set, frozenset of str.
"""
