from typing import Any, NoReturn
from simplibs.exception import ParamError
# Outers
from ....exceptions import SimplibsValidateError


def raise_invalid_flag(
    decorator: str,
    name: str,
    value: Any,
) -> NoReturn:
    """Raise a ParamError when an on/off option of a decorator is not a real bool.

    Args:
        decorator: Name of the decorator that was configured (e.g. "validate_call").
        name: The option name (e.g. "check_return").
        value: The rejected value.

    Raises:
        ParamError: Always (also catchable as `SimplibsValidateError` and `TypeError`).
    """

    # 1. Raise the card
    raise ParamError(
        error_name="VALIDATE_CALL_INVALID_FLAG_ERROR",
        label=name,
        expected="True or False.",
        value=value,
        problem=(
            f"Option '{name}={value!r}' of {decorator}() is not a bool.",
            "A text or a number would be read as True, so the option would be switched on by accident.",
        ),
        how_to_fix=f"Pass {name}=True or {name}=False.",
        exception=(SimplibsValidateError, TypeError),
    )


_DESIGN_NOTES = """
# raise_invalid_flag — Decorator Diagnostic Helper

## Purpose
Single point of failure for an on/off option that is not a bool. Shared by every
flag of validate_call (`check_return`, `materialize_iterators`); the option's
name is carried by the card's label and message.

## Why Strict
`check_return="no"` is truthy, so it used to switch return validation ON. A flag
that silently does the opposite of what its value says is worse than an error.
"""
