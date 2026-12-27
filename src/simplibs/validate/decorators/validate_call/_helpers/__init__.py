from .compile_parameter_rules import compile_parameter_rules
from .compile_return_rule import compile_return_rule
from .find_iterable_parameters import find_iterable_parameters
from .get_context_string import get_context_string
from .is_bypass_parameter import is_bypass_parameter
from .lazy_signature_state import lazy_signature_state
from .materialize_iterator_arguments import materialize_iterator_arguments
from .needs_annotation_resolution import needs_annotation_resolution
from .resolve_parameter_annotation import resolve_parameter_annotation
from .resolve_signature import resolve_signature
from .should_validate import should_validate
from .unwrap_validate_call import unwrap_validate_call
from .validate_value import validate_value
from .verify_decorator_options import verify_decorator_options
from .verify_exception_option import verify_exception_option
from .verify_flag_options import verify_flag_options
from .read_validate_call_settings import read_validate_call_settings


_DESIGN_NOTES = """
# Validate Call Internal Helpers Sub-Package

## Purpose
Internal compilation helpers used by `@validate_call` at decoration time to compile
signature type annotations and override rules into executable `Rule` pipelines, as
well as selective unwrapping utilities for pipeline normalization.

## Internal Components Registry

| Component                 | Type     | Description                                                                     |
| :------------------------ | :------- | :------------------------------------------------------------------------------ |
| `compile_parameter_rules` | Function | Compiles parameter type annotations and custom overrides into a rule dictionary.|
| `compile_return_rule`     | Function | Compiles the return type annotation into a `Rule` if return validation is active.|
| `find_iterable_parameters` | Function | Finds validated parameters annotated as `Iterable[T]` (decoration time). |
| `materialize_iterator_arguments`   | Function | Replaces one-shot iterator arguments with tuples (call time).                   |
| `get_context_string`      | Function | Safely extracts formatted diagnostic context strings from target functions.     |
| `is_bypass_parameter`     | Function | Identifies whether a parameter is the reserved "_validate_call" per-call bypass flag.|
| `lazy_signature_state` | Function | Builds state from the resolved signature at decoration time, or at the first call if a name is not defined yet. |
| `needs_annotation_resolution` | Function | Detects strings and forward references in an annotation (also nested). |
| `resolve_parameter_annotation` | Function | Turns a variadic `*args: X` / `**kwargs: X` annotation into `tuple[X, ...]` / `dict[str, X]`, and `InitVar[T]` into `T`. |
| `resolve_signature` | Function | Returns the signature with string annotations evaluated (only those that needed it). |
| `should_validate`         | Function | Evaluates at call time whether validation checks should run for a given call.   |
| `read_validate_call_settings` | Function | Returns the options of the outermost `@validate_call` layer.|
| `unwrap_validate_call`    | Function | Recursively strips existing `@validate_call` wrapper layers from a target function.|
| `validate_value` | Function | Validates one value and adds the `exception=` classes to a failure — shared with `validate_dataclass`. |
| `verify_exception_option` | Function | Requires `exception=` to be None, an exception class or a tuple of them — shared with `validate_dataclass`. |
| `verify_decorator_options` | Function | Checks `check` / `overrides` (shape, unknown names, overrides left out by `check`) — shared with `validate_dataclass`. |
| `verify_flag_options`     | Function | Requires on/off options (`check_return`, `materialize_iterators`) to be real bools. |
"""
