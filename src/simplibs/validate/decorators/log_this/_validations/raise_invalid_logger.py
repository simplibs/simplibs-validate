from typing import Any, NoReturn
from simplibs.exception import ParamError
# Outers
from ....exceptions import SimplibsValidateError


def raise_invalid_logger(
    logger: Any
) -> NoReturn:
    """Raise a ParamError for a `logger` without the methods of a logger.

    Raises:
        ParamError: Always (also catchable as `SimplibsValidateError`).
    """

    # 1. Raise the card
    raise ParamError(
        error_name="LOG_THIS_INVALID_LOGGER_ERROR",
        label="logger",
        expected="None, a logging.Logger or an object with isEnabledFor, log and error.",
        value=logger,
        problem=f"Option 'logger={logger!r}' of log_this() is not a logger.",
        how_to_fix="Pass logging.getLogger(...) or leave the option out.",
        exception=(SimplibsValidateError, TypeError),
    )


_DESIGN_NOTES = """
# raise_invalid_logger — log_this Diagnostic Helper

## Purpose
Raise a ParamError for a `logger` without the methods of a logger. Raised when the decorator is applied, so the mistake does not surface on the
first call.
"""
