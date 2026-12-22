from .log_this import log_this
from .unwrap_call_decorators import unwrap_call_decorators
from .validate_call import validate_call
from .validate_dataclass import validate_dataclass


_DESIGN_NOTES = """
# Decorators Sub-Package

## Purpose
Core decorators for function argument and return validation, dataclass field enforcement,
runtime execution logging and the removal of the call decorators.

## Internal Components Registry

| Component            | Type      | Description                                                                |
| :------------------- | :-------- | :------------------------------------------------------------------------- |
| `log_this`           | Decorator | Emits structured entry/exit/timing/exception logs via the module logger.   |
| `unwrap_call_decorators` | Function | Strips every `validate_call` and `log_this` layer from a callable.     |
| `validate_call`      | Decorator | Validates function arguments and return values against typing rules.       |
| `validate_dataclass` | Decorator | Validates dataclass field values on instance construction.                 |
"""
