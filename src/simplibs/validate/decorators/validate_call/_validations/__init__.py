from .raise_invalid_check import raise_invalid_check
from .raise_invalid_exception import raise_invalid_exception
from .raise_invalid_flag import raise_invalid_flag
from .raise_invalid_overrides import raise_invalid_overrides
from .raise_no_iterable_parameter import raise_no_iterable_parameter
from .raise_no_rule_for_checked_param import raise_no_rule_for_checked_param
from .raise_no_rule_for_return import raise_no_rule_for_return
from .raise_not_callable import raise_not_callable
from .raise_override_excluded_by_check import raise_override_excluded_by_check
from .raise_unknown_parameter_names import raise_unknown_parameter_names
from .raise_unresolvable_annotation import raise_unresolvable_annotation


_DESIGN_NOTES = """
# Validate Call Internal Diagnostic Helpers Sub-Package

## Purpose
Internal diagnostic helpers used by `validate_call` compilation steps to raise
structured `ParamError` exceptions when validation requirements cannot be met
(e.g., missing annotations or override rules).

## Internal Components Registry

| Component                         | Type     | Description                                                                     |
| :-------------------------------- | :------- | :------------------------------------------------------------------------------ |
| `raise_invalid_check`             | Function | Raises `ParamError` when `check` is not a collection of parameter names.        |
| `raise_invalid_exception`         | Function | Raises `ParamError` when `exception` is not an exception class or a tuple of them. |
| `raise_invalid_flag`              | Function | Raises `ParamError` when an on/off option is not a real bool.                   |
| `raise_invalid_overrides`         | Function | Raises `ParamError` when `overrides` is not a dict of name -> Rule/callable.    |
| `raise_no_iterable_parameter` | Function | Raises when `materialize_iterators=True` has no `Iterable[T]` parameter to act on. |
| `raise_no_rule_for_checked_param` | Function | Raises `ParamError` when a parameter listed in `check` lacks a rule source.     |
| `raise_no_rule_for_return`        | Function | Raises `ParamError` when `check_return=True` is set without a return annotation.|
| `raise_not_callable`              | Function | Raises `ParamError` when `validate_call` is applied to a non-callable.          |
| `raise_override_excluded_by_check`| Function | Raises `ParamError` when an override belongs to a parameter `check` leaves out. |
| `raise_unknown_parameter_names`   | Function | Raises `ParamError` when `check` / `overrides` names a parameter that does not exist. |
| `raise_unresolvable_annotation` | Function | Raises `ParamError` when a string annotation cannot be evaluated. |
"""
