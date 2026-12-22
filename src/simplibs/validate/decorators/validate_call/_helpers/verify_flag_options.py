from typing import Any
# Outers
from .._validations import raise_invalid_flag


def verify_flag_options(
    decorator: str,
    **flags: Any,
) -> None:
    """Require every given on/off option to be a real `bool`.

    Args:
        decorator: Name of the decorator being configured, for the error card.
        **flags: Option name -> the value the caller passed, e.g.
            `check_return=check_return`.

    Raises:
        ParamError: For the first option whose value is not `True` or `False`.
    """
    for name, value in flags.items():
        if not isinstance(value, bool):
            raise_invalid_flag(decorator, name, value)


_DESIGN_NOTES = """
# verify_flag_options — Strict On/Off Option Check

## Purpose
Makes `check_return="yes"` an error instead of "True". Called by validate_call
before anything else, so a wrong flag fails at the line of the decorator.

## Why `isinstance(value, bool)` and Not `value in (True, False)`
`1 == True` and `0 == False`, so the membership test would let `1` and `0` through.
`isinstance` accepts only the two real bools, which is what the signature promises.

## Why a Helper and Not an Inline Loop
Two flags today, but a third one costs one more keyword here and nothing else.
The error card names the option, so a caller sees which of them was wrong.
"""
