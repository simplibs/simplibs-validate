from typing import Any, NoReturn
from simplibs.exception import ParamError
# Outers
from ....exceptions import SimplibsValidateError


def raise_invalid_has_keys(
    has_keys: Any
) -> NoReturn:
    """Raise a ParamError for a `has_keys` that is not a collection of keys.

    Raises:
        ParamError: Always (also catchable as `SimplibsValidateError` and `TypeError`).
    """

    # 1. Raise the card
    raise ParamError(
        error_name="MAPPING_RULE_INVALID_HAS_KEYS_ERROR",
        label="has_keys",
        expected="A collection of keys, e.g. a tuple.",
        value=has_keys,
        problem=f"Option 'has_keys={has_keys!r}' is not a collection of keys.",
        how_to_fix="Pass the keys in a tuple, e.g. has_keys=('id',), or use has_key='id' for one key.",
        exception=(SimplibsValidateError, TypeError),
    )


_DESIGN_NOTES = """
# raise_invalid_has_keys — mapping_rule Diagnostic Helper

## Purpose
A text is iterable, so `has_keys="ab"` used to be read as the keys "a" and "b".
"""
