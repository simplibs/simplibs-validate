from .CallDecoratorSettings import CallDecoratorSettings
from .get_call_decorator_settings import get_call_decorator_settings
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
| `CallDecoratorSettings` | Class | The result of `get_call_decorator_settings`.                          |
| `get_call_decorator_settings` | Function | Reads the options of the `validate_call` and `log_this` layers. |
| `log_this`           | Decorator | Emits structured entry/exit/timing/exception logs via the module logger.   |
| `unwrap_call_decorators` | Function | Strips every `validate_call` and `log_this` layer from a callable.     |
| `validate_call`      | Decorator | Validates function arguments and return values against typing rules.       |
| `validate_dataclass` | Decorator | Validates dataclass field values on instance construction.                 |
"""
