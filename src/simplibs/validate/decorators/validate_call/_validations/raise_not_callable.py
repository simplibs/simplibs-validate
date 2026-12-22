from typing import Any, NoReturn
from simplibs.exception import ParamError
# Outers
from ....exceptions import SimplibsValidateError


def raise_not_callable(func: Any) -> NoReturn:
    """Raise a ParamError when validate_call is applied to something that is not callable.

    Args:
        func: The rejected value that was passed in place of a function.

    Raises:
        ParamError: Always (also catchable as `SimplibsValidateError` and `TypeError`).
    """

    # 1. Raise the card
    raise ParamError(
        error_name="VALIDATE_CALL_NOT_CALLABLE_ERROR",
        label="func",
        expected="A function (or another callable) to decorate.",
        value=func,
        problem=(
            f"validate_call() received {func!r}, which is not callable.",
            "The decorator can only wrap a function.",
        ),
        how_to_fix=(
            "Apply it directly above a function: @validate_call.",
            "Pass options as keywords only: @validate_call(check=('name',)).",
        ),
        exception=(SimplibsValidateError, TypeError),
    )


_DESIGN_NOTES = """
# raise_not_callable — validate_call Diagnostic Helper

## Purpose
Single point of failure for `validate_call(42)` / `validate_call("name")`. Without
it, the first thing to touch the value is `inspect.signature`, whose bare
`TypeError` says nothing about the decorator being misused.

## Why Only Here
`func` is the one argument of validate_call that is positional, so it is the one
a caller can fill with the wrong thing by accident (`@validate_call("check")`
instead of `@validate_call(check=...)`). Every other option is keyword-only.
"""
