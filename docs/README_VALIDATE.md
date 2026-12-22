# 🎯 `validate` — The Entry Point

Every validation in this library ends in one of two functions, and both take either a `Rule` from `simplibs-rules` or any plain
predicate (a function or a lambda that returns a truthy or falsy value). `validate` checks a value and answers or raises, `raise_invalid`
raises the error that belongs to a rule without evaluating anything.

```python
from simplibs.validate import raise_invalid, validate
```

## 🧭 Table of Contents

* [`validate`](#validate)
* [`raise_invalid`](#raise_invalid)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../README.md#-the-entry-point--validate-and-raise_invalid)

### `validate`

The one entry point. Pass the value and the rule; on success you get `True` (or the value itself with `return_value=True`), on failure an
exception is raised (or `False` with `return_bool=True`).

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `value` | `Any` | required | The tested value. |
| `rule` | `Rule \| Callable[[Any], bool]` | required | A `Rule` instance or any callable that returns a truthy or falsy result. |
| `value_name` | `str \| None` | `None` | Name of the value in the error report. |
| `context` | `str \| None` | `None` | Extra free-text context in the error report. |
| `return_bool` | `bool` | `False` | If `True`, a failed check returns `False` instead of raising. |
| `return_value` | `bool` | `False` | If `True`, a passed check returns the value instead of `True`. |

```python
from simplibs.rules import greater_than, is_integer
from simplibs.validate import validate

validate(5, is_integer & greater_than(0))                      # -> True
validate(5, is_integer & greater_than(0), return_value=True)  # -> 5
validate(-5, greater_than(0), return_bool=True)                # -> False
validate(-5, greater_than(0), value_name="age")                # -> raises: age must be greater than 0
validate(4, lambda value: value % 2 == 0)                      # -> True
```

**A `Rule` and a plain callable fail differently.** A `Rule` builds its own detailed `ValidationError` (it knows what it checked and why it
failed). A plain callable only says yes or no, so a failure is wrapped in a generic `ValidationError` that names the value and the callable.
Use a `Rule` when the reason matters.

**`return_bool` and `return_value` combine.** With both set, a failed check returns `False` and a passed check returns the value.

[▲ Back to top](#-table-of-contents)

---

### `raise_invalid`

The unconditional counterpart: raises the validation error that belongs to the rule, without evaluating anything. It is for code that has
already decided a value is wrong by other means and wants the same kind of error a failed `validate` would have produced.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `value` | `Any` | required | The value reported as invalid. |
| `rule` | `Rule \| Callable[[Any], bool]` | required | The rule whose error is raised. |
| `value_name` | `str \| None` | `None` | Name of the value in the error report. |
| `context` | `str \| None` | `None` | Extra free-text context in the error report. |

```python
from simplibs.rules import greater_than
from simplibs.validate import raise_invalid

raise_invalid(-5, greater_than(0), value_name="age")           # -> raises: age must be greater than 0
```

[▲ Back to top](#-table-of-contents)

---

### Errors of this package

`validate` and `raise_invalid` define no error of their own. A failed check raises the `ValidationError` of the rule, or, for a plain
callable, the generic `ValidationError` of `simplibs-exception`. Neither carries the marker `SimplibsValidateError`, which is reserved for
mistakes in the configuration of the library itself (see [README_EXCEPTIONS](README_EXCEPTIONS.md)).

---

[⬅️ Back to main README](../README.md#-the-entry-point--validate-and-raise_invalid)
