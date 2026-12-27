from inspect import isclass
from typing import Any
# Outers
from .._validations import raise_invalid_exception


def verify_exception_option(
    decorator: str,
    exception: Any,
) -> None:
    """Require `exception=` to be None, an exception class or a non-empty tuple of them.

    `OSError`, `ExceptionGroup` and their subclasses are refused too: Python cannot build one
    object that is both such an exception and the `TypeError` / `ValueError` of a validation
    error.

    Args:
        decorator: Name of the decorator being configured, for the error card.
        exception: The value the caller passed.

    Raises:
        ParamError: If the value is anything else.
    """
    if exception is None:
        return

    items = exception if isinstance(exception, tuple) else (exception,)
    if not items or not all(
        isclass(item) and issubclass(item, Exception) and not issubclass(item, (OSError, BaseExceptionGroup))
        for item in items
    ):
        raise_invalid_exception(decorator, exception)


_DESIGN_NOTES = """
# verify_exception_option — Strict Check of `exception=`

## Purpose
`with_exception()` ignores values it cannot use, so a mistake such as passing an instance
or a text would silently produce unmarked errors. The decorators refuse it when applied.

## What Is Refused
Instances, `BaseException` subclasses outside `Exception`, lists, an empty tuple and every
other value. A list is refused to keep the same shape as the signature promises.

`OSError`, `BaseExceptionGroup` (so also `ExceptionGroup`) and their subclasses, and with
them a marker derived from one of these, have their own memory layout and constructor, so
they cannot be combined with the builtin of a validation card. Without this check the
decorator would be accepted and the first failing call would raise an unrelated `TypeError`.
"""
