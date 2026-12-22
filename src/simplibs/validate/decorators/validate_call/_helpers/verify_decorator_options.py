import inspect
from typing import Any, Callable
from simplibs.rules import Rule
# Outers
from .._validations import (
    raise_invalid_check,
    raise_invalid_overrides,
    raise_override_excluded_by_check,
    raise_unknown_parameter_names,
)
# Inners
from .is_bypass_parameter import is_bypass_parameter

# Collections `check` may be. A str is deliberately absent: it is a collection of
# characters, and `name in "username"` is a substring test, not a membership test.
_NAME_COLLECTIONS = (tuple, list, set, frozenset)


def verify_decorator_options(
    decorator: str,
    func: Callable[..., Any],
    signature: inspect.Signature,
    *,
    check: Any,
    overrides: Any,
) -> None:
    """Make sure `check` and `overrides` can do what they say, before any rule is built.

    Shared by validate_call and validate_dataclass (for a dataclass the "parameters"
    are the fields of its generated `__init__`).

    Args:
        decorator: Name of the decorator being configured, for the error cards.
        func: The decorated function, or the dataclass `__init__` — used for messages.
        signature: Its plain `inspect.Signature` (parameter names are all that is read).
        check: The caller's `check` option, as given.
        overrides: The caller's `overrides` option, as given.

    Raises:
        ParamError: If `check` is not a collection of strings, `overrides` is not a
            dict of str -> Rule/callable, a name does not belong to a parameter, or
            an override belongs to a parameter that `check` leaves out.
    """

    # 1. `check` — a collection of names
    if check is not None and not (
        isinstance(check, _NAME_COLLECTIONS) and all(isinstance(name, str) for name in check)
    ):
        raise_invalid_check(decorator, check)

    # 2. `overrides` — a dict of name -> Rule | callable
    if overrides is not None:
        if not isinstance(overrides, dict):
            raise_invalid_overrides(decorator, overrides, f"It is a {type(overrides).__name__}, not a dict.")
        for name, rule in overrides.items():
            if not isinstance(name, str):
                raise_invalid_overrides(decorator, overrides, f"The key {name!r} is not a string.")
            if not (isinstance(rule, Rule) or callable(rule)):
                raise_invalid_overrides(
                    decorator, overrides, f"The value for '{name}' is neither a Rule nor a callable: {rule!r}.",
                )

    # 3. Every named parameter must exist. The reserved "_validate_call" switch is
    #    never validated (compile_parameter_rules skips it), so it is not a target.
    known = tuple(
        name for name, param in signature.parameters.items() if not is_bypass_parameter(param)
    )
    if check is not None:
        unknown = [name for name in check if name not in known]
        if unknown:
            raise_unknown_parameter_names(decorator, func, "check", unknown, known)
    if overrides:
        unknown = [name for name in overrides if name not in known]
        if unknown:
            raise_unknown_parameter_names(decorator, func, "overrides", unknown, known)

    # 4. An override for a parameter that `check` filters out would never run
    if check is not None and overrides:
        excluded = [name for name in overrides if name not in check]
        if excluded:
            raise_override_excluded_by_check(decorator, func, excluded)


_DESIGN_NOTES = """
# verify_decorator_options — Input Check of `check` and `overrides`

## Purpose
validate_call is a validation library, so it validates its own arguments.
Without this step a typo (`check=("nmae",)`, `overrides={"nmae": rule}`) made the
decorator do nothing at all, and the value it was meant to protect passed unchecked.

## 1. Shared by validate_call and validate_dataclass
Both take the same two options with the same meaning, and both compile rules
through compile_parameter_rules, so the check lives next to it and the dataclass
decorator imports it. The decorator's name is a parameter, which keeps the
messages accurate. The error names are literal and carry no decorator name
(`DECORATOR_INVALID_CHECK_ERROR`, ...), because one card serves both decorators
and a name has to be greppable as a plain string.

## 2. Runs Before Any Rule Is Built
Order: shape of `check`, shape of `overrides`, unknown names, overrides excluded by
`check`. Only plain parameter names are read, so it works on the unresolved signature
and never depends on annotation resolution (see validate_call's design notes, 11).

## 3. What Counts as a Parameter
Every name in the signature except the reserved `_validate_call` switch. A name of
a variadic parameter (`args`, `kwargs`) is valid: an override then applies to the
whole tuple / dict, as documented in resolve_parameter_annotation.

## 4. `**kwargs` Does Not Make Every Name Valid
`check` and `overrides` address *parameters*: for `**options` the name is
`options` (the whole dict), never an individual keyword that may arrive later.
So a name that is not a parameter is unknown even for a function with `**kwargs`.

## 5. `check=()` Is Allowed
An empty collection is an explicit, deliberate "validate nothing" and is not guessed
to be a mistake.
"""
