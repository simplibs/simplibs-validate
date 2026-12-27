from typing import Any, NoReturn
from simplibs.exception import ParamError
# Outers
from ....exceptions import SimplibsValidateError


def raise_invalid_exception(
    decorator: str,
    value: Any,
) -> NoReturn:
    """Raise a ParamError when `exception=` of a decorator is not usable.

    Args:
        decorator: Name of the decorator that was configured.
        value: The rejected value.

    Raises:
        ParamError: Always (also catchable as `SimplibsValidateError` and `TypeError`).
    """

    # 1. Raise the card
    raise ParamError(
        error_name="DECORATOR_INVALID_EXCEPTION_ERROR",
        label="exception",
        expected="An exception class, a non-empty tuple of exception classes or None.",
        value=value,
        problem=(
            f"Option 'exception' of {decorator}() cannot be used to mark validation errors.",
            "It must be derived from Exception, and not from OSError or ExceptionGroup.",
        ),
        how_to_fix="Pass the class itself, for example exception=MyLibraryError.",
        exception=(SimplibsValidateError, TypeError),
    )


_DESIGN_NOTES = """
# raise_invalid_exception — Decorator Diagnostic Helper

## Purpose
Single point of failure for an unusable `exception=`, shared by `validate_call` and
`validate_dataclass`.
"""
