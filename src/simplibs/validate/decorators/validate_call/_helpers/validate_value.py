from typing import Any, cast
from simplibs.exception import SimpleException
from simplibs.rules import Rule


def validate_value(
    rule: Rule,
    value: Any,
    *,
    value_name: str,
    context: str,
    exception: type[Exception] | tuple[type[Exception], ...] | None,
) -> None:
    """Validate one value and add the caller's exception classes to a failure.

    Args:
        rule: The compiled rule of the parameter, field or return value.
        value: The tested value.
        value_name: The name shown in the error card.
        context: The context shown in the error card.
        exception: Extra classes the error must also be catchable as, or None.

    Raises:
        SimpleException: The rule's own error, also an instance of `exception` when given.
    """
    # 1. Run the rule
    try:
        rule.validate(value, value_name=value_name, context=context)
        return
    except SimpleException as error:
        if exception is None:
            raise
        # mypy: the method is typed against a protocol, which the class itself does not satisfy
        marked = cast(BaseException, error.with_exception(exception))  # type: ignore[misc]

    # 2. Raised outside of `except`, so the unmarked original is not chained to the copy
    raise marked


_DESIGN_NOTES = """
# validate_value — One Validation With the Caller's Marker

## Purpose
The single place where `exception=` of `validate_call` and `validate_dataclass` is applied.
The error is created by the rule, so it is finished when it arrives here;
`with_exception()` of `simplibs-exception` returns a copy with the extra parents and keeps
the text, fields, cause and traceback.

## Why the Raise Is Outside of `except`
Raising inside the block would set `__context__` of the copy to the original error, and the
traceback would show the same failure twice. `raise ... from` would avoid that only by
overwriting the cause and the context the rule chose.

## What Is Not Marked
An exception that is not a `SimpleException` (a custom rule raising a plain `ValueError`)
passes through unchanged: there is no supported way to add a parent to it.
"""
