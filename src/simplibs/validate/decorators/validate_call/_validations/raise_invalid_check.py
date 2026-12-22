from typing import Any, NoReturn
from simplibs.exception import ParamError
# Outers
from ....exceptions import SimplibsValidateError


def raise_invalid_check(
    decorator: str,
    check: Any,
) -> NoReturn:
    """Raise a ParamError when `check` is not a collection of parameter names.

    Args:
        decorator: Name of the decorator that was configured
            ("validate_call" / "validate_dataclass").
        check: The rejected value.

    Raises:
        ParamError: Always (also catchable as `SimplibsValidateError` and `TypeError`).
    """

    # 1. Raise the card
    raise ParamError(
        error_name="DECORATOR_INVALID_CHECK_ERROR",
        label="check",
        expected="A tuple (or list) of parameter names, e.g. check=('name', 'age').",
        value=check,
        problem=(
            f"Option 'check={check!r}' of {decorator}() is not a collection of names.",
            "A single string would be read as a text to search in, not as one name.",
        ),
        how_to_fix=(
            "Pass a tuple of strings: check=('name',).",
            "Pass check=None to validate every annotated parameter.",
        ),
        exception=(SimplibsValidateError, TypeError),
    )


_DESIGN_NOTES = """
# raise_invalid_check — Decorator Diagnostic Helper

## Purpose
Single point of failure for a `check` that is not a collection of names. Shared by
validate_call and validate_dataclass through verify_decorator_options.

## Why a Plain String Is the Case That Matters
`check="name"` looks right and used to "work" for the wrong reason: the filter is
`name not in check`, which on a string is a *substring* test, so `check="username"`
also selected the parameters `user` and `name`. Rejecting the string removes that
whole class of silent mistakes.

## Accepted Shapes
tuple, list, set, frozenset of str. The order of names is never used.
"""
