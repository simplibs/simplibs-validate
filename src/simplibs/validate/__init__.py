from .decorators import (
    CallDecoratorSettings,
    get_call_decorator_settings,
    log_this,
    unwrap_call_decorators,
    validate_call,
    validate_dataclass,
)
from .exceptions import SimplibsValidateError
from .raise_invalid import raise_invalid
from .tools import (
    override_rules,
    validated_type,
)
from .validate import validate
from .validators import (
    boolean_rule,
    container_rule,
    float_rule,
    integer_rule,
    mapping_rule,
    number_rule,
    string_rule,
    type_rule,
    validate_bool,
    validate_container,
    validate_float,
    validate_int,
    validate_mapping,
    validate_number,
    validate_str,
    validate_type,
)

__all__ = [
    # validate — the one entry point and its unconditional counterpart
    "validate",
    "raise_invalid",
    # decorators — validation and logging of calls and dataclasses
    "log_this",
    "validate_call",
    "validate_dataclass",
    "unwrap_call_decorators",
    "get_call_decorator_settings",
    "CallDecoratorSettings",
    # tools — reusable validated types and per-parameter rule overrides
    "override_rules",
    "validated_type",
    # validators — ready-made validation functions and the rules they are composed from
    "boolean_rule",
    "container_rule",
    "float_rule",
    "integer_rule",
    "mapping_rule",
    "number_rule",
    "string_rule",
    "type_rule",
    "validate_bool",
    "validate_container",
    "validate_float",
    "validate_int",
    "validate_mapping",
    "validate_number",
    "validate_str",
    "validate_type",
    # exceptions — origin of every error the library raises
    "SimplibsValidateError",
]


_DESIGN_NOTES = """
# simplibs-validate — Package Root

## Purpose
The validation layer on top of `simplibs-rules`: one entry point (`validate`), ready-made
validators for the common types, decorators that validate calls and dataclasses, and
reusable validated types.

## Internal Components Registry

| Component                      | Type        | Description                                                                |
| :----------------------------- | :---------- | :------------------------------------------------------------------------- |
| `validate`                     | Function    | Validates a value against a rule or callable; returns it, a bool, or raises.|
| `raise_invalid`                | Function    | Unconditionally raises the validation error belonging to a rule.           |
| `decorators`                   | Folder      | `validate_call`, `validate_dataclass`, `log_this`, unwrapping and reading of their layers. |
| `tools`                        | Folder      | `override_rules` and `validated_type`.                                     |
| `validators`                   | Folder      | Type-specific validation functions and the rule factories behind them.     |
| `exceptions`                   | Folder      | `SimplibsValidateError`, the origin marker of every error card.            |
| `testing`                      | Domain      | Assertion contracts for validated types and wrappers (imported on its own).|

## What the Root Exports
Everything from `decorators`, `tools`, `validators`, the `validate` / `raise_invalid`
functions and `SimplibsValidateError`. The names are imported explicitly, so what the
root offers is what this file says it does.

## What the Root Deliberately Does NOT Export
`testing` is a domain with an `__all__` of its own and is imported as
`simplibs.validate.testing`, because test helpers have no place in the namespace of
production code.

## `__all__`
Defined here and in `testing/` only. The sub-packages `decorators`, `tools`,
`validators` and `exceptions` are plain re-imports without one.
"""
