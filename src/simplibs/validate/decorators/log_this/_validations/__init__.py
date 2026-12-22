from .raise_invalid_exclude import raise_invalid_exclude
from .raise_invalid_max_items import raise_invalid_max_items
from .raise_unknown_exclude_names import raise_unknown_exclude_names


_DESIGN_NOTES = """
# Log This Diagnostic Helpers Sub-Package

## Purpose
Structured ParamError raisers for `@log_this` configuration mistakes, mirroring the
`_validations` package of `validate_call`.

## Internal Components Registry

| Component                | Type     | Description                                                           |
| :----------------------- | :------- | :-------------------------------------------------------------------- |
| `raise_invalid_exclude`   | Function | Raises a ParamError for an `exclude` that is not a collection of names.   |
| `raise_invalid_max_items` | Function | Raises a ParamError for a `max_items` that is not None or a positive int. |
| `raise_unknown_exclude_names` | Function | Raises a ParamError for `exclude` names that are not parameters (function without `**kwargs`). |
"""
