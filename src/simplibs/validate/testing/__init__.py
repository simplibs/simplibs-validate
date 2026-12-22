from .assert_type_contract import assert_type_contract
from .assert_type_validate_call_integration import assert_type_validate_call_integration
from .assert_validate_wrapper import assert_validate_wrapper

__all__ = [
    # assertions — contract checks for validated types and validator wrappers
    "assert_type_contract",
    "assert_type_validate_call_integration",
    "assert_validate_wrapper",
]


_DESIGN_NOTES = """
# Testing Sub-Package

## Purpose
Assertion helpers and contract orchestrators used to verify validated types,
`@validate_call` integration and the top-level validation wrapper functions.

## Domain Folder: `__all__`
It is imported on its own (`simplibs.validate.testing`), so it defines an `__all__`;
the root of the library does not re-export it.

## Internal Components Registry

| Component                               | Type     | Description                                                                   |
| :-------------------------------------- | :------- | :---------------------------------------------------------------------------- |
| `assert_type_contract`                  | Function | Master contract test orchestrator validating `validated_type()` type aliases. |
| `assert_type_validate_call_integration` | Function | Asserts that a validated type functions correctly inside `@validate_call`.    |
| `assert_validate_wrapper`               | Function | Validates top-level functional wrapper functions (`validate_int`, etc.).      |
"""
