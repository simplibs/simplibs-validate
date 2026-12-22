import dataclasses
from typing import Any


def find_factory_defaults(cls: type[Any]) -> frozenset[str]:
    """Names of the init fields that get their default from a `default_factory`.

    Args:
        cls: The dataclass being decorated.

    Returns:
        The names of every field that is an `__init__` parameter and was declared
        with `field(default_factory=...)`.
    """
    return frozenset(
        field.name
        for field in dataclasses.fields(cls)
        if field.init and field.default_factory is not dataclasses.MISSING
    )


_DESIGN_NOTES = """
# find_factory_defaults — default_factory Field Finder

## Purpose
Tells validate_dataclass which fields must not be validated when they are left out of
the constructor call. The generated `__init__` gives such a parameter the default
`<factory>` — an internal marker of the `dataclasses` module — and replaces it with
the real value only inside its own body. The wrapper validates *before* that, so it
saw the marker, and the marker is not a `list`:

    @validate_dataclass
    @dataclass
    class C:
        items: list = field(default_factory=list)

    C()    # used to raise ValidationError: <factory> is not a list

## Why Names and Not "Skip Every Default"
A normal default (`x: int = "oops"`) is a real value and is validated on purpose (see
validate_call's design notes, section 4). Only the factory marker is not a value, so
only fields declared with a factory are exempt — and only while the caller leaves them
at that marker. A value the caller passes explicitly is validated like any other.

## Why `field.init`
A field with `init=False` is not an `__init__` parameter at all, so there is nothing to skip.
"""
