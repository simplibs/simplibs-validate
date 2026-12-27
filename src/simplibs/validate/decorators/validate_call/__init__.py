from .validate_call import validate_call
from ._helpers import (
    compile_parameter_rules,
    lazy_signature_state,
    unwrap_validate_call,
    validate_value,
    verify_decorator_options,
    verify_exception_option,
)
from ._helpers import is_bypass_parameter, read_validate_call_settings


_DESIGN_NOTES = """
# Validate Call Sub-Package

## Purpose
Provides the `@validate_call` decorator for annotation-driven runtime argument
and return value validation of synchronous and asynchronous functions.

## Internal Components Registry

| Component                  | Type      | Description                                                                         |
| :------------------------- | :-------- | :---------------------------------------------------------------------------------- |
| `validate_call`            | Decorator | Decorates functions to validate inputs and outputs against type annotations.        |
| `compile_parameter_rules`  | Function  | Re-exported for `validate_dataclass`, which compiles its fields the same way.        |
| `lazy_signature_state`     | Function  | Re-exported for `validate_dataclass`: resolves annotations once, on first need.      |
| `verify_decorator_options` | Function  | Re-exported for `validate_dataclass`: checks `check` and `overrides`.                |
| `validate_value`           | Function  | Re-exported for `validate_dataclass`: applies `exception=` to a failed validation.  |
| `verify_exception_option`  | Function  | Re-exported for `validate_dataclass`: checks `exception=`.                          |
| `is_bypass_parameter`      | Function  | Re-exported for `log_this`, which leaves the reserved switch out of its records.     |
| `read_validate_call_settings` | Function | Re-exported for `get_call_decorator_settings`. |
| `unwrap_validate_call`     | Function  | Re-exported for `unwrap_call_decorators`.                                           |
| `_constants`               | Folder    | Constants shared by the helpers (the bypass parameter name); not exported.           |
| `_helpers`                 | Folder    | Signature, annotation and rule helpers of the decorator; not exported.               |
| `_validations`             | Folder    | Error raisers of the decorator; not exported.                                        |

## Layering & Design
The re-exports exist because a folder with a leading underscore may not be
imported from outside its owner, and `validate_dataclass`, `log_this` and
`unwrap_call_decorators` need these helpers. None of them is public: the root does not export them.
"""
