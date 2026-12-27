from typing import Any, NoReturn
from simplibs.exception import ParamError
# Outers
from ....exceptions import SimplibsValidateError


def raise_not_loggable(
    func: Any
) -> NoReturn:
    """Raise a ParamError for a decorated object that is not callable.

    Raises:
        ParamError: Always (also catchable as `SimplibsValidateError`).
    """

    # 1. Raise the card
    raise ParamError(
        error_name="LOG_THIS_NOT_CALLABLE_ERROR",
        label="func",
        expected="A function or another callable.",
        value=func,
        problem=f"log_this() cannot wrap {func!r}, it is not callable.",
        how_to_fix="Apply log_this to a function or a method.",
        exception=(SimplibsValidateError, TypeError),
    )


_DESIGN_NOTES = """
# raise_not_loggable — log_this Diagnostic Helper

## Purpose
Raise a ParamError for a decorated object that is not callable. Raised when the decorator is applied, so the mistake does not surface on the
first call.
"""
