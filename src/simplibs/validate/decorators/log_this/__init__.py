from .log_this import log_this
from ._helpers import unwrap_log_this
from ._helpers import read_log_this_settings


_DESIGN_NOTES = """
# Log This Sub-Package

## Purpose
Provides the `@log_this` decorator, giving functions entry, exit, timing and
exception logging integrated into the decorated function's module logger.

## Internal Components Registry

| Component      | Type      | Description                                                                      |
| :------------- | :-------- | :------------------------------------------------------------------------------- |
| `log_this`     | Decorator | Decorates functions to automatically log entry, execution time, and errors.      |
| `read_log_this_settings` | Function | Re-exported for `get_call_decorator_settings`. |
| `unwrap_log_this` | Function | Re-exported for `unwrap_call_decorators`.                                     |
| `_helpers`     | Folder    | Argument formatting, repr limits, logger lookup and unwrapping; not exported.    |
| `_types`       | Folder    | The data shapes shared by the helpers; not exported.                             |
| `_validations` | Folder    | Error raisers of the decorator; not exported.                                    |
"""
