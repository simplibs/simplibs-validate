# 🏷️ `validate/exceptions` — Where an Error Came From

The `exceptions` folder holds the one class the library defines: `SimplibsValidateError`. It is an empty marker, a label that says "this error
came from `simplibs-validate`". It carries no logic; the logic of an error lives in the card it is mixed into.

```python
from simplibs.validate import SimplibsValidateError
```

## 🧭 Table of Contents

* [`SimplibsValidateError`](#simplibsvalidateerror)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../README.md#-exceptions--where-an-error-came-from)

### `SimplibsValidateError`

An empty class that inherits only from `Exception`. Every error of the configuration (a decorator, a tool, a validator that is set up
wrongly) is raised as a `simplibs.exception` card (`ParamError`) that wraps a builtin and carries this marker, so one raised error is at the
same time the card, the builtin and the marker:

```python
from simplibs.exception import ParamError
from simplibs.validate import SimplibsValidateError, validate_call

try:
    validate_call(42)
except SimplibsValidateError as error:
    print(isinstance(error, ParamError), isinstance(error, TypeError))       # -> True True
```

**Which one to catch.** Catch `SimplibsValidateError` to handle everything that came from this library, the builtin (`TypeError`,
`ValueError`) to keep an existing `except` working, and `ParamError` to handle every card of the `simplibs` family.

**Which builtin.** A wrong *kind* of argument (a text where a collection of names belongs, a flag that is not a bool, something that is not
callable) is a `TypeError`. A right kind with a wrong *content* (a name that is not a parameter, two options that contradict each other, a missing
rule) is a `ValueError`.

**What it does not mark.** A value that fails validation raises a `ValidationError` — the one built by the rule, or, for a plain callable, by
`simplibs-exception` — and that does not carry the marker. The marker is for the person who configures the library, not for the data that
is being checked. To mark failed data with your own class, see
[`exception`](decorators/README_DECORATORS.md#marking-errors-with-exception) of the decorators.

**Error names.** An error name says what went wrong and carries no library prefix; the origin is the marker. The element the error belongs to
comes first (`VALIDATE_CALL_…`, `LOG_THIS_…`), and `DECORATOR_…` is shared by `validate_call` and `validate_dataclass`.

[▲ Back to top](#-table-of-contents)

---

### Errors of this package

The folder defines no error card of its own, only the marker. The complete list of error names, with the builtin each one wraps and the
situation that raises it, is in the [Exceptions](../README.md#-exceptions) section of the main README, and each folder lists its own in its
README.

---

[⬅️ Back to main README](../README.md#-exceptions--where-an-error-came-from)
