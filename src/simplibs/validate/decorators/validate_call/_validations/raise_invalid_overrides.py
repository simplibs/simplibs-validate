from typing import Any, NoReturn
from simplibs.exception import ParamError
# Outers
from ....exceptions import SimplibsValidateError


def raise_invalid_overrides(
    decorator: str,
    overrides: Any,
    reason: str,
) -> NoReturn:
    """Raise a ParamError when `overrides` is not a dict of name -> Rule/callable.

    Args:
        decorator: Name of the decorator that was configured
            ("validate_call" / "validate_dataclass").
        overrides: The rejected value.
        reason: One sentence saying what exactly is wrong with it.

    Raises:
        ParamError: Always (also catchable as `SimplibsValidateError` and `TypeError`).
    """

    # 1. Raise the card
    raise ParamError(
        error_name="DECORATOR_INVALID_OVERRIDES_ERROR",
        label="overrides",
        expected="A dict mapping parameter names (str) to a Rule or a callable predicate.",
        value=overrides,
        problem=(
            f"Option 'overrides' of {decorator}() is not valid.",
            reason,
        ),
        how_to_fix=(
            "Pass a dict: overrides={'age': greater_than(0)}.",
            "Build it with override_rules(age=greater_than(0)).",
            "Pass overrides=None when there is nothing to add.",
        ),
        exception=(SimplibsValidateError, TypeError),
    )


_DESIGN_NOTES = """
# raise_invalid_overrides — Decorator Diagnostic Helper

## Purpose
Single point of failure for an `overrides` of the wrong shape: not a dict, a key
that is not a string, or a value that is neither a Rule nor a callable. Shared by
validate_call and validate_dataclass through verify_decorator_options.

## Why `reason` Is a Parameter
Three different mistakes share one error name, so the card says which one it is
instead of the caller having to guess. Before this check, `overrides=[1]` ended
in a bare `AttributeError: 'list' object has no attribute 'get'` from the
middle of rule compilation.
"""
