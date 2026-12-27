from typing import Any, NoReturn
from simplibs.exception import ParamError
# Outers
from ....exceptions import SimplibsValidateError


def raise_invalid_log_flag(
    name: str,
    value: Any
) -> NoReturn:
    """Raise a ParamError for an on/off option that is not a bool.

    Raises:
        ParamError: Always (also catchable as `SimplibsValidateError`).
    """

    # 1. Raise the card
    raise ParamError(
        error_name="LOG_THIS_INVALID_FLAG_ERROR",
        label=name,
        expected="True or False.",
        value=value,
        problem=f"Option '{name}={value!r}' of log_this() is not a bool.",
        how_to_fix="Pass True or False.",
        exception=(SimplibsValidateError, TypeError),
    )


_DESIGN_NOTES = """
# raise_invalid_log_flag — log_this Diagnostic Helper

## Purpose
Raise a ParamError for an on/off option that is not a bool. Raised when the decorator is applied, so the mistake does not surface on the
first call.
"""
