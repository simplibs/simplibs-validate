# ✅ `validate/validators` — Ready-Made Checks

One `validate_*` function for each common type, with the constraints as plain keyword arguments, and a `*_rule` factory behind each of them that
returns the `Rule` without running it. This page holds what is true of all of them; each function has its own README with the full parameter table.

```python
from simplibs.validate import string_rule, validate_str
```

## 🧭 Table of Contents

* [Two layers](#two-layers)
* [What every validator has in common](#what-every-validator-has-in-common)
* [The validators](#the-validators)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../../README.md#-validators--ready-made-checks)

## Two layers

A `validate_*` function is a thin wrapper: it builds the rule with the matching `*_rule` factory from the constraints it was given and hands the
rule to `validate()`. The factory lives in `validators/rules/` and does the real work, so the same constraints can be used in two ways:

```python
from simplibs.validate import string_rule, validate_str

validate_str("ab", min_length=3, return_bool=True)    # -> False

rule = string_rule(min_length=3, starts_with="user_") # built once ...
rule.is_valid("user_ann")                             # -> True
rule.is_valid("ann")                                  # -> False
```

For repeated validation against the same constraints, build the rule once and reuse it instead of calling `validate_*` in a loop.

## What every validator has in common

* **The common options.** `value` is the tested value; `value_name` and `context` improve the error report; `return_bool=True` answers `False` instead of
  raising; `return_value=True` returns the value instead of `True`.
* **`None` means "not given".** Every constraint defaults to `None` (or `False` for a flag), and only a constraint you pass takes part. The two
  exceptions are `has_key` of `mapping_rule` and `has_item` of `container_rule`, which default to the `UNSET` sentinel because `None` is a valid
  key and a valid item, so `has_item=None` means "the value must contain `None`".
* **Constraints are combined with AND.** The rule is the type check plus every given constraint, built from at most one `AllOf`, which stops at
  the first one that fails.
* **Contradictory constraints are an error.** `length` together with `min_length` or `max_length` raises `ParamError` (from `simplibs-rules`)
  instead of one of them being ignored.

## The validators

| Function | Rule factory | Validates |
|----------|--------------|-----------|
| `validate_bool` | `boolean_rule` | A boolean, optionally an exact one. |
| `validate_container` | `container_rule` | A non-string container: length, uniqueness, an item, subset or superset, a rule for every item. |
| `validate_float` | `float_rule` | A float: comparisons, range, sign, closeness to a target, finiteness. |
| `validate_int` | `integer_rule` | An integer: comparisons, range, sign, divisibility, remainder. |
| `validate_mapping` | `mapping_rule` | Any `Mapping`: length, one key, several keys. |
| `validate_number` | `number_rule` | Any number: comparisons, range, sign, membership. |
| `validate_str` | `string_rule` | A string: length, prefix, suffix, substring, regex, blankness, membership. |
| `validate_type` | `type_rule` | A class or type object: subclass, identity, membership. |

➡️ [README_VALIDATE_BOOL](README_VALIDATE_BOOL.md)

➡️ [README_VALIDATE_CONTAINER](README_VALIDATE_CONTAINER.md)

➡️ [README_VALIDATE_FLOAT](README_VALIDATE_FLOAT.md)

➡️ [README_VALIDATE_INT](README_VALIDATE_INT.md)

➡️ [README_VALIDATE_MAPPING](README_VALIDATE_MAPPING.md)

➡️ [README_VALIDATE_NUMBER](README_VALIDATE_NUMBER.md)

➡️ [README_VALIDATE_STR](README_VALIDATE_STR.md)

➡️ [README_VALIDATE_TYPE](README_VALIDATE_TYPE.md)

## Errors of this package

The validators define no error of their own. A value that fails a constraint raises the `ValidationError` of the rule (or returns `False` with
`return_bool=True`), and a contradictory setting raises the `ParamError` of `simplibs-rules`. See the [Exceptions](../../README.md#-exceptions)
section of the main README for the errors of the configuration of this library.

---

[⬅️ Back to main README](../../README.md#-validators--ready-made-checks)
