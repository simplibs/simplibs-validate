# ⚖️ `simplibs-validate`

[![PyPI](https://img.shields.io/pypi/v/simplibs-validate)](https://pypi.org/project/simplibs-validate/)
[![Python](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org/downloads/)
[![Licence](https://img.shields.io/badge/licence-MIT-green)](https://github.com/simplibs/simplibs-validate/blob/main/LICENSE)
[![tests](https://github.com/simplibs/simplibs-validate/actions/workflows/tests.yml/badge.svg)](https://github.com/simplibs/simplibs-validate/actions)

**Check a value, a call or a whole dataclass in one line — and know exactly why it was refused.**

[`simplibs-rules`](https://pypi.org/project/simplibs-rules/) defines the atomic `Rule` objects and lets you compose them
with `|`, `&` and `~`. `simplibs-validate` turns a rule into an action: a single `validate()` call, a ready-made
`validate_*` function for each common type, or a decorator that validates a function or a dataclass from its own
type hints. The one idea behind all of it is that the *definition* of a value carries its constraints, so there is
nothing to keep in sync and nothing to forget.

```python
from simplibs.validate import validate
from simplibs.rules import is_integer, greater_than

validate(5, is_integer & greater_than(0))             # -> True
validate(-5, is_integer & greater_than(0))            # -> raises: -5 is not greater than 0
```

---

## 🧭 The Core Philosophy

The usual way to validate is a few `if not isinstance(...)` lines at the top of each function, an error message written
by hand each time, and a type hint that says one thing while the code checks another. Options that switch checks on
and off are read loosely, so a misspelled name quietly turns a check into a no-op, and the one argument that should
never reach a log file reaches it through `**kwargs`. `simplibs-validate` takes those traps seriously:

* **One entry point.** `validate()` takes a `Rule` or a plain predicate and either returns, answers `True`/`False`,
  or raises. Everything else in the library ends in that call.
* **The annotation is the contract.** `@validate_call` and `@validate_dataclass` read the type hints that are already
  there. A value is not described twice, so the two descriptions cannot drift apart.
* **The decorator is checked too.** `check`, `overrides` and the flags are validated when the decorator is applied. A
  typo in a parameter name, a flag that is not a `bool` or an override for a parameter that `check` leaves out is an
  error at import time, not a check that silently never runs.
* **Strict by default, relaxed on purpose.** Defaults are validated, a one-shot iterator is refused until you ask
  for `materialize_iterators`, and a call may opt out with the reserved `_validate_call` parameter.
* **Small, composable pieces.** Each `validate_*` is a thin wrapper over a `*_rule` factory. Build the rule once, reuse it
  in a loop, and combine it with the operators of `simplibs-rules`.
* **Secrets stay out of logs.** `log_this` masks a parameter by name — and a key inside `**kwargs` as well — and never
  renders the masked value at all.
* **An error says what, why and how to fix it.** Every refusal is a structured card, and every error that comes from the
  configuration carries the marker `SimplibsValidateError`, so it can be told from any other error.

```python
from simplibs.validate import validate_call

def register(name: str, age: int): ...

validate_call(register, check=("nmae",))              # -> raises: 'nmae' is not a parameter of register()
```

---

## 📦 Installation

```bash
pip install simplibs-validate
```

Requires Python 3.11+. Runtime dependencies (installed automatically):
[`simplibs-rules`](https://pypi.org/project/simplibs-rules/) (the `Rule` objects and the atomic checks everything here is composed from),
[`simplibs-exception`](https://pypi.org/project/simplibs-exception/) (the structured error cards),
[`simplibs-sentinels`](https://pypi.org/project/simplibs-sentinels/) (`UNSET`, which tells "argument not given" from `None`).
The helpers for testing your own validated types need `pytest`: `pip install simplibs-validate[testing]`.

> ⚠️ **Migration note for 1.0.0.** What used to be accepted silently is now refused when the decorator is applied:
> a misspelled name in `check` or `overrides`, a `check` that is a plain string, a flag that is not a `bool`, a misspelled
> name in `exclude`. `container_rule(has_item=None)` now means "must contain `None`" (it used to mean "no constraint"),
> and `mapping_rule` accepts any `Mapping`, not only a `dict`. Read the [changelog](https://github.com/simplibs/simplibs-validate/blob/main/CHANGELOG.md) before upgrading.

---

## 🚀 Quick Start in 60 Seconds

### Level 1: One-off validation

```python
from simplibs.validate import validate
from simplibs.rules import is_integer, greater_than

validate(5, is_integer & greater_than(0))                      # -> True
validate(5, is_integer & greater_than(0), return_value=True)  # -> 5
validate("x", is_integer, return_bool=True)                    # -> False
```

### Level 2: Ready-made validators

```python
from simplibs.validate import validate_int, validate_str

validate_str("user@example.com", contains="@", min_length=5)   # -> True
validate_int(42, greater_than=0, divisible_by=2)               # -> True
validate_int(41, divisible_by=2, return_bool=True)             # -> False
```

### Level 3: Self-validating functions

```python
from simplibs.validate import validate_call

@validate_call
def create_user(name: str, age: int) -> dict:
    return {"name": name, "age": age}

create_user("Alice", 30)                              # -> {'name': 'Alice', 'age': 30}
create_user("Alice", "30")                            # -> raises: age must be an int
```

A function that declares the reserved parameter `_validate_call: bool = True` can skip its own validation for one call:

```python
from simplibs.validate import validate_call

@validate_call
def double(x: int, _validate_call: bool = True) -> int:
    return x * 2

double(4)                                             # -> 8
double("4")                                           # -> raises: x must be an int
double("4", _validate_call=False)                     # -> '44'
```

### Level 4: Reusable types and dataclasses

```python
from dataclasses import dataclass, field
from simplibs.rules import greater_than
from simplibs.validate import validate_dataclass, validated_type

PositiveInt = validated_type(int, greater_than(0))

@validate_dataclass
@dataclass
class Order:
    quantity: PositiveInt
    tags: list[str] = field(default_factory=list)

Order(3)                                              # -> Order(quantity=3, tags=[])
Order(0)                                              # -> raises: quantity must be greater than 0
```

---

## 🛠️ Architecture & Package Structure

```
src/simplibs/validate/
├── validate.py            ◄── validate(): the one entry point
├── raise_invalid.py       ◄── raise_invalid(): the unconditional counterpart
├── validators/            ◄── validate_* functions and the *_rule factories they compose
├── decorators/            ◄── validate_call, validate_dataclass, log_this, unwrap_call_decorators
├── tools/                 ◄── validated_type, override_rules
├── exceptions/            ◄── SimplibsValidateError, the origin marker of every error
└── testing/               ◄── assert_* contracts for validated types and wrappers
```

The root exports functions and the marker class: every name listed below is imported from `simplibs.validate`.
The test helpers are a domain of their own and are imported through their folder, so that production code does not
see them:

```python
from simplibs.validate import validate, validate_call, validate_str   # functions
from simplibs.validate import SimplibsValidateError                    # the origin marker of every error
from simplibs.validate.testing import assert_type_contract            # test helpers
```

---

## 🎯 The Entry Point — `validate` and `raise_invalid`

Every validation ends in one of two functions. Both take a `Rule` or a plain predicate; a `Rule` answers through its own
`validate()` and `build_exception()`, a plain function is called directly and, on failure, wrapped in a generic card.

| Function        | Description / Parameters                                                                                                                                              |
|-----------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `validate`      | Checks a value against a rule and returns `True` (`return_value=True`: the value), `False` (`return_bool=True`) or raises (`value`, `rule`, keyword-only: `value_name=None`, `context=None`, `return_bool=False`, `return_value=False`). |
| `raise_invalid` | Raises the card that belongs to a rule without evaluating anything, for code that has already decided a value is wrong (`value`, `rule`, keyword-only: `value_name=None`, `context=None`). |

➡️ [README_VALIDATE](https://github.com/simplibs/simplibs-validate/blob/main/docs/README_VALIDATE.md)

---

## ✅ `validators/` — Ready-Made Checks

One `validate_*` function for each common type, with the constraints as plain keyword arguments, and a `*_rule` factory
behind each of them that returns the `Rule` without running it. Every validator also takes the four options `value_name`,
`context`, `return_bool` and `return_value`, which are described once in each README. A constraint that is not shown with
a default is off (`None` or `False`) until you give it.

| Function             | Description / Parameters                                                                                                                                                                                                                                                 |
|----------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `validate_bool`      | A boolean, optionally an exact one (`value`, keyword-only: `equals`).                                                                                                                                                                                                    |
| `validate_container` | A non-string container: length, uniqueness, one item, subset or superset, a rule for every item (`value`, keyword-only: `min_length`, `max_length`, `length`, `unique=False`, `has_item`, `subset_of`, `superset_of`, `for_each`).                                         |
| `validate_float`     | A float: comparisons, range, sign, closeness to a target, finiteness (`value`, keyword-only: `greater_than`, `greater_or_equal`, `less_than`, `less_or_equal`, `in_range`, `positive`, `negative`, `close_to_target`, `close_to_rel_tol=1e-09`, `close_to_abs_tol=0.0`, `finite=True`, `equals`, `not_equals`, `is_in`, `not_in`). |
| `validate_int`       | An integer: comparisons, range, sign, divisibility, remainder (`value`, keyword-only: `greater_than`, `greater_or_equal`, `less_than`, `less_or_equal`, `in_range`, `positive`, `negative`, `divisible_by`, `has_remainder`, `equals`, `not_equals`, `is_in`, `not_in`). |
| `validate_mapping`   | Any `Mapping` (a `dict`, a read-only view, `os.environ`): length, one key, several keys (`value`, keyword-only: `min_length`, `max_length`, `length`, `has_key`, `has_keys`).                                                                                            |
| `validate_number`    | Any number (`int`, `float`, `Decimal`, ...): comparisons, range, sign, membership (`value`, keyword-only: `greater_than`, `greater_or_equal`, `less_than`, `less_or_equal`, `in_range`, `positive`, `negative`, `equals`, `not_equals`, `is_in`, `not_in`).             |
| `validate_str`       | A string: length, prefix, suffix, substring, regex, blankness, membership (`value`, keyword-only: `min_length`, `max_length`, `length`, `starts_with`, `ends_with`, `contains`, `is_substring_of`, `regex_search`, `is_blank`, `equals`, `not_equals`, `is_in`, `not_in`). |
| `validate_type`      | A class or type object: subclass, identity, membership (`value`, keyword-only: `subclass_of`, `equals`, `not_equals`, `is_in`, `not_in`).                                                                                                                                |

The rule factories have the same constraints and return a `Rule`: `boolean_rule`, `container_rule`, `float_rule`,
`integer_rule`, `mapping_rule`, `number_rule`, `string_rule` and `type_rule`. For repeated validation against the same
constraints, build the rule once and reuse it instead of calling `validate_*` in a loop.

➡️ [README_VALIDATORS](https://github.com/simplibs/simplibs-validate/blob/main/docs/validators/README_VALIDATORS.md)

---

## 🎀 `decorators/` — Validation Built Into the Definition

Decorators that make a function or a dataclass validate itself from its own annotations, and one that logs a call
without imposing any logging configuration. `unwrap_call_decorators` takes `validate_call` and `log_this` off again, and
`get_call_decorator_settings` reads their options first, so that they are not lost.

| Decorator            | Description / Parameters                                                                                                                                                                                                                              |
|----------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `validate_call`      | Validates the arguments (and, on request, the return value) of a sync or async function on every call (`func=None`, keyword-only: `check=None`, `overrides=None`, `check_return=False`, `materialize_iterators=False`, `exception=None`).                                    |
| `validate_dataclass` | Validates every field of a dataclass when an instance is built, before any field is assigned; a `field(default_factory=...)` that is left out is not validated and an `InitVar[T]` is validated as `T` (`cls=None`, keyword-only: `check=None`, `overrides=None`, `exception=None`). |
| `log_this`           | Logs the entry, the result, the time and the exception of a call through the logger of the function's own module (`func=None`, keyword-only: `level=10`, `exclude=()`, `log_result=True`, `max_items=10`, `log_exceptions=True`, `logger=None`).            |

| Function                 | Description / Parameters                                                                                                   |
|--------------------------|----------------------------------------------------------------------------------------------------------------------------|
| `unwrap_call_decorators` | Returns a callable without its `validate_call` and `log_this` layers; a bound method stays bound (`func`).                 |
| `get_call_decorator_settings` | Returns the options of the `validate_call` and `log_this` layers as `CallDecoratorSettings` (`func`).                      |

`exception=MyLibraryError` on `validate_call` or `validate_dataclass` makes every failed validation catchable also as your
own class.

➡️ [README_DECORATORS](https://github.com/simplibs/simplibs-validate/blob/main/docs/decorators/README_DECORATORS.md)

---

## 🧰 `tools/` — Reusable Types and Rule Overrides

| Function         | Description / Parameters                                                                                                         |
|------------------|----------------------------------------------------------------------------------------------------------------------------------|
| `validated_type` | Names a reusable `Annotated[type, rule, ...]` once, for use in many annotations (`type_`, `*rules`).                               |
| `override_rules` | Builds the `overrides` mapping of a decorator from keyword arguments, checking every value on the way (`**rules`).                 |

➡️ [README_TOOLS](https://github.com/simplibs/simplibs-validate/blob/main/docs/tools/README_TOOLS.md)

---

## 🏷️ `exceptions/` — Where an Error Came From

| Class                   | Description                                                                                                                      |
|-------------------------|----------------------------------------------------------------------------------------------------------------------------------|
| `SimplibsValidateError` | An empty marker (it inherits only from `Exception`) mixed into every error of the configuration, so one `except` catches them all. |

➡️ [README_EXCEPTIONS](https://github.com/simplibs/simplibs-validate/blob/main/docs/README_EXCEPTIONS.md)

---

## 🧪 `testing/` — Contracts for Validated Types

The helpers for the layer this library owns — the wrappers, the decorators and the validated types — not for the
atomic rules (for those, see `assert_rule_contract` in `simplibs-rules`). They are imported from
`simplibs.validate.testing`.

| Function                                | Description / Parameters                                                                                                                                          |
|-----------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `assert_validate_wrapper`               | Verifies that a `validate_*` function wraps its `*_rule` factory faithfully: the signature, the delegation and both return modes.                                   |
| `assert_type_contract`                  | Runs the whole rule contract against a `validated_type()`, and optionally against its behaviour under `@validate_call`.                                             |
| `assert_type_validate_call_integration` | Verifies that a custom type annotation is intercepted and enforced on the parameters of a `@validate_call` function.                                                |

➡️ [README_ASSERT_VALIDATE_WRAPPER](https://github.com/simplibs/simplibs-validate/blob/main/docs/testing/README_ASSERT_VALIDATE_WRAPPER.md)

➡️ [README_ASSERT_TYPE_CONTRACT](https://github.com/simplibs/simplibs-validate/blob/main/docs/testing/README_ASSERT_TYPE_CONTRACT.md)

➡️ [README_ASSERT_TYPE_VALIDATE_CALL_INTEGRATION](https://github.com/simplibs/simplibs-validate/blob/main/docs/testing/README_ASSERT_TYPE_VALIDATE_CALL_INTEGRATION.md)

---

## ⚠️ Exceptions

The only class this library defines is `SimplibsValidateError`, an empty marker that tells where an error came from. Every
error of the configuration is a structured [`simplibs.exception`](https://pypi.org/project/simplibs-exception/) card
(`ParamError`) that wraps a builtin (`TypeError` or `ValueError`) and carries the marker, so it can be caught as the card, as
the builtin or as `SimplibsValidateError`:

```python
from simplibs.validate import SimplibsValidateError, validate_call

try:
    validate_call(42)
except SimplibsValidateError as error:
    print(error.error_name)                           # -> VALIDATE_CALL_NOT_CALLABLE_ERROR
```

An error name says what went wrong and carries no library prefix: the element it belongs to comes first (`VALIDATE_CALL_…`,
`LOG_THIS_…`), and `DECORATOR_…` is shared by `validate_call` and `validate_dataclass`. A value that fails a rule is a different
case: it raises the `ValidationError` of the rule (or, for a plain predicate, of `simplibs-exception`), which does not carry the marker.
To mark those with a class of your own, use the `exception` option of the decorators.

| Error name                                  | Class        | Wraps        | Raised when                                                                                         |
|---------------------------------------------|--------------|--------------|-----------------------------------------------------------------------------------------------------|
| `VALIDATE_CALL_NOT_CALLABLE_ERROR`          | `ParamError` | `TypeError`  | `validate_call` is applied to something that is not callable                                        |
| `VALIDATE_CALL_INVALID_FLAG_ERROR`          | `ParamError` | `TypeError`  | `check_return` or `materialize_iterators` is not a real `bool`                                      |
| `VALIDATE_CALL_NO_RULE_FOR_PARAM_ERROR`     | `ParamError` | `ValueError` | A parameter named in `check` has neither an annotation nor an override                              |
| `VALIDATE_CALL_NO_RULE_FOR_RETURN_ERROR`    | `ParamError` | `ValueError` | `check_return=True` is set but the function has no return annotation                                |
| `VALIDATE_CALL_NO_ITERABLE_PARAM_ERROR`     | `ParamError` | `ValueError` | `materialize_iterators=True` is set but no validated parameter is annotated `Iterable[T]`           |
| `VALIDATE_CALL_UNRESOLVABLE_ANNOTATION_ERROR` | `ParamError` | `TypeError` | A string annotation cannot be evaluated when the function is first called                           |
| `VALIDATE_DATACLASS_NOT_A_DATACLASS_ERROR`  | `ParamError` | `TypeError`  | `validate_dataclass` is applied to a class that is not a dataclass                                  |
| `DECORATOR_INVALID_CHECK_ERROR`             | `ParamError` | `TypeError`  | `check` is not a tuple, list, set or frozenset of strings                                           |
| `DECORATOR_INVALID_OVERRIDES_ERROR`         | `ParamError` | `TypeError`  | `overrides` is not a dict of names to rules or predicates                                           |
| `DECORATOR_INVALID_EXCEPTION_ERROR`         | `ParamError` | `TypeError`  | `exception` is not an exception class or a tuple of them, or is an `OSError` or an exception group |
| `DECORATOR_UNKNOWN_PARAMETER_ERROR`         | `ParamError` | `ValueError` | `check` or `overrides` names a parameter that does not exist                                        |
| `DECORATOR_OVERRIDE_EXCLUDED_ERROR`         | `ParamError` | `ValueError` | An override belongs to a parameter that `check` leaves out                                          |
| `LOG_THIS_INVALID_EXCLUDE_ERROR`            | `ParamError` | `TypeError`  | `exclude` is not a tuple, list, set or frozenset of strings                                         |
| `LOG_THIS_UNKNOWN_EXCLUDE_NAME_ERROR`       | `ParamError` | `ValueError` | `exclude` names a parameter that does not exist (for a function without `**kwargs`)                 |
| `LOG_THIS_INVALID_MAX_ITEMS_ERROR`          | `ParamError` | `ValueError` | `max_items` is neither `None` nor a positive `int`                                                  |
| `OVERRIDE_RULES_INVALID_ERROR`              | `ParamError` | `ValueError` | A value given to `override_rules` is neither a `Rule` nor a callable                                |
| `VALIDATED_TYPE_MISSING_RULE_ERROR`         | `ParamError` | `ValueError` | `validated_type` is called with a type and no rule                                                  |
| `VALIDATED_TYPE_RULE_INVALID_ERROR`         | `ParamError` | `ValueError` | A rule given to `validated_type` is neither a `Rule` nor a callable                                 |

---

## 🔭 About the library, from the author's point of view

`simplibs-validate` used to bundle the rule engine itself. That engine now lives in its own library,
[`simplibs-rules`](https://pypi.org/project/simplibs-rules/), so that the atomic predicates can be depended on without the
entry points and decorators defined here. What remains is deliberately focused: `validate()`, the `validate_*` layer and the
decorators, with room to grow as real use shows which wrappers are worth adding.

---

## 🔗 Related libraries

* **[`simplibs-rules`](https://pypi.org/project/simplibs-rules/)** — the `Rule` base class, the operators and every
  built-in predicate (`is_integer`, `greater_than`, ...) that this library composes and runs.
* **[`simplibs-types`](https://pypi.org/project/simplibs-types/)** *(in progress)* — reusable, named validated types built on
  `simplibs-rules`, for sharing one constraint definition across many annotations.
* **[`simplibs-exception`](https://pypi.org/project/simplibs-exception/)** — the structured error cards behind every error
  raised here.
* **[`simplibs-sentinels`](https://pypi.org/project/simplibs-sentinels/)** — `UNSET`, which lets `has_key` and `has_item`
  accept `None` as a real value.

---

## ☯️ About simplibs

All libraries in the **simplibs** (Simple Libraries) ecosystem share a common
engineering philosophy:

* **Dyslexia-friendly:**
We actively minimize cognitive load. Code is atomized into small, self-contained units,
files are named directly after the logical task they perform, and explanations describe
*why* something is designed, not just *what* it is.
* **Programmer's Zen:**
Nothing should be missing, and nothing should be superfluous. We value clean execution
paths and robust, understandable code architectures over rushed, messy feature sets.
* **Defensive Style:**
We actively anticipate edge cases and failure modes so that only safe operational paths
remain. Our code is built to degrade gracefully rather than crash unexpectedly.
* **Minimalism:**
Find the most direct path to the goal in as few operational steps as possible without
taking shortcuts on safety, readability, or completeness.
* **Code as Craft:**
Code should be pleasant to look at, readable at a glance, and evoke structural harmony.
We treat software engineering as a precision trade.

---

### 🤝 Contributing & Community

This is an **open-source project** built with love and care. We strongly believe in
community collaboration and welcome any feedback, bug reports, or feature ideas!

* **Want to contribute?** Feel free to open an Issue or submit a Pull Request.
* **Want to get in touch?** If you'd like to discuss the project further, collaborate,
  or just say hello, feel free to open a GitHub Issue or start a Discussion.

---

### 📝 License

This library is released under the **MIT License**. Build great things!

---
