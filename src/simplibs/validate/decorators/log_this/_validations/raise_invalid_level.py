from typing import Any, NoReturn
from simplibs.exception import ParamError
# Outers
from ....exceptions import SimplibsValidateError


def raise_invalid_level(
    level: Any
) -> NoReturn:
    """Raise a ParamError for a `level` that is not an int.

    Raises:
        ParamError: Always (also catchable as `SimplibsValidateError`).
    """

    # 1. Raise the card
    raise ParamError(
        error_name="LOG_THIS_INVALID_LEVEL_ERROR",
        label="level",
        expected="A logging level as an int.",
        value=level,
        problem=f"Option 'level={level!r}' of log_this() is not an int.",
        how_to_fix="Pass a constant of the logging module, e.g. level=logging.INFO.",
        exception=(SimplibsValidateError, TypeError),
    )


_DESIGN_NOTES = """
# raise_invalid_level — log_this Diagnostic Helper

## Purpose
Raise a ParamError for a `level` that is not an int. Raised when the decorator is applied, so the mistake does not surface on the
first call.
"""
