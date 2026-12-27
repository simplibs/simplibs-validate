from .raise_invalid_exclude import raise_invalid_exclude
from .raise_invalid_log_flag import raise_invalid_log_flag
from .raise_invalid_level import raise_invalid_level
from .raise_invalid_logger import raise_invalid_logger
from .raise_invalid_max_items import raise_invalid_max_items
from .raise_not_loggable import raise_not_loggable
from .raise_unknown_exclude_names import raise_unknown_exclude_names


_DESIGN_NOTES = """
# Log This Diagnostic Helpers Sub-Package

## Purpose
Structured ParamError raisers for `@log_this` configuration mistakes, mirroring the
`_validations` package of `validate_call`.

## Internal Components Registry

| Component                | Type     | Description                                                           |
| :----------------------- | :------- | :-------------------------------------------------------------------- |
| `raise_invalid_log_flag` | Function | Raises a ParamError for a flag that is not a bool. |
| `raise_invalid_level` | Function | Raises a ParamError for a `level` that is not an int. |
| `raise_invalid_logger` | Function | Raises a ParamError for an unusable `logger`. |
| `raise_not_loggable` | Function | Raises a ParamError for an object that is not callable. |
| `raise_invalid_exclude`   | Function | Raises a ParamError for an `exclude` that is not a collection of names.   |
| `raise_invalid_max_items` | Function | Raises a ParamError for a `max_items` that is not None or a positive int. |
| `raise_unknown_exclude_names` | Function | Raises a ParamError for `exclude` names that are not parameters (function without `**kwargs`). |
"""
