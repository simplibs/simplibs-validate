# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/),
and this project adheres to [Semantic Versioning](https://semver.org/).

---

## [1.3.1] - 2026-12-27

### 🐛 Fixed

* `log_this` no longer writes the reserved `_validate_call` switch into its records while it is True. A call with
  `_validate_call=False` still shows it. A parameter of that name with another annotation than `bool` is logged as before.
* `validate_call` and `validate_dataclass` refuse `ExceptionGroup`, `BaseExceptionGroup` and classes derived from them as
  `exception=` when the decorator is applied (`DECORATOR_INVALID_EXCEPTION_ERROR`). They used to be accepted, and the first
  failed validation ended in an unrelated `TypeError`.

---

## [1.3.0] - 2026-12-27

### ✨ Added

* `get_call_decorator_settings(func)`, exported from the root: returns the options of the `@validate_call` and `@log_this`
  layers of a callable. A library that replaces these layers reads them before `unwrap_call_decorators()`, so that
  `check`, `overrides`, `exception`, `exclude`, `logger` and the other options are no longer lost.
* `CallDecoratorSettings`, the type of its result.

### 🔒 Security

* `log_this(exclude=...)` no longer writes a masked value into the log when the call fails. The failure record used to
  hold the full traceback, and an exception message (for example of a validation error) could quote the value. With a
  non-empty `exclude` it now holds only the places in the code and the exception classes, without `exc_info`.

### 🐛 Fixed

* `log_this` checks `level`, `log_result`, `log_exceptions`, `logger` and the decorated object when it is applied.
  A text such as `log_result="no"` used to count as True. New errors: `LOG_THIS_NOT_CALLABLE_ERROR`,
  `LOG_THIS_INVALID_LEVEL_ERROR`, `LOG_THIS_INVALID_FLAG_ERROR`, `LOG_THIS_INVALID_LOGGER_ERROR`.
* `mapping_rule` / `validate_mapping` refuse a text as `has_keys` (`"ab"` was read as the keys `a` and `b`). New error
  `MAPPING_RULE_INVALID_HAS_KEYS_ERROR`.
* `validate_dataclass` copies `check` and `overrides`, so a later change of them cannot remove a check.

### 🔄 Changed

* `check` and `overrides` of `validate_call` are copied when the decorator is applied. Changing the passed collections
  afterwards has no effect, also for a function whose rules are built on the first call.

---

## [1.2.1] - 2026-12-26

### 🔄 Changed

* The check that every error carries `SimplibsValidateError` is done by `assert_exception_origin()` of
  `simplibs-exception` instead of a copy of its own. It also covers the validating decorators used in the sources.
  The development dependency is raised to `simplibs-exception>=1.5.0`; nothing changes for users of the library.

---

## [1.2.0] - 2026-12-26

### ✨ Added

* **`exception` option of `validate_call` and `validate_dataclass`**: an exception class, or a tuple of them, that every
  failed validation can also be caught as, typically the marker class of a library built on top. The error keeps its
  class, builtin and report. Errors of the configuration and errors raised by the decorated code are not changed.
* New error `DECORATOR_INVALID_EXCEPTION_ERROR` for an unusable value of `exception`.

### 🔄 Changed

* The dependency is raised to `simplibs-exception>=1.4.0` (`with_exception()`).

---

## [1.1.0] - 2026-12-22

### ✨ Added

* `unwrap_call_decorators(func)`, exported from the root: returns a callable without its `@validate_call` and `@log_this` layers, in any order and depth. Decorators of your own are kept and mark where it stops; the settings of the removed layers are dropped.

### 🐛 Fixed

* **`validate_call` works on bound methods.** `validate_call(obj.validated_method)`, the same with a validated `classmethod` reached through its class, and with a validated `async` method, lost `self` / `cls` and raised `TypeError: ... missing 1 required positional argument`.
* **`log_this` no longer logs a logged bound method twice.** `log_this(obj.logged_method)` now replaces the existing layer, as it does for a plain function; the logged signature no longer contains `self`.

---

## [1.0.0] - 2026-12-22

### 🔄 Changed

* **Breaking — the options of the decorators are validated when the decorator is applied.** A misspelled name in `check` or `overrides`, a `check` that is a plain string, an override for a parameter that `check` leaves out, a flag (`check_return`, `materialize_iterators`) that is not a `bool` and `validate_call(<something not callable>)` now raise `ParamError`; they used to be accepted and silently did nothing. Applies to `validate_call` and `validate_dataclass`; the error suggests the closest real name.
* **Breaking — `container_rule(has_item=None)` and `validate_container(has_item=None)` now require the container to hold `None`.** `has_item` defaults to the `UNSET` sentinel, as `has_key` of `mapping_rule` already did; `None` used to mean "no constraint". Leave the argument out to add no constraint.
* **`mapping_rule` and `validate_mapping` accept any `collections.abc.Mapping`**, not only a `dict`: `MappingProxyType`, `ChainMap`, `UserDict` and `os.environ` pass now. Everything that passed before still passes; the validated value is a `Mapping`, not necessarily a `dict`.
* **`log_this(exclude=...)` is validated when the decorator is applied.** It must be a tuple, list, set or frozenset of strings (a plain string used to be matched as a substring), and for a function without `**kwargs` a name that is not a parameter is an error instead of masking nothing.
* **`log_this` shows a dict in insertion order**, not sorted; `reprlib` sorted the keys only when they could be compared, so the order in the log depended on the key types.
* **Wrapper markers refer to their own wrapper.** `_is_validate_call_wrapper`, `_is_validate_dataclass_wrapper` and `_is_log_this_wrapper` point at the wrapper itself instead of being `True`, so a decorator written with `functools.wraps` that sits between two layers is no longer peeled off with them; the arguments are then validated by both layers.
* **Dependencies** are raised to the newest versions: `simplibs-exception>=1.3.0`, `simplibs-sentinels>=1.0.0`, `simplibs-rules>=1.0.0`. With `simplibs-rules` 1.0.0 an annotation `-> None` is accepted by `check_return=True`.
* **`assert_type_contract` and the rule contract it runs require custom rules to carry `SimplibsRulesError`** (a requirement of `simplibs-rules` 1.0.0); rules composed of the atomic rules already do.

### ✨ Added

#### Exceptions

* `SimplibsValidateError` — an empty marker (inherits only from `Exception`) in the new `exceptions/` sub-package, exported from the root; every error card the library raises is `exception=(SimplibsValidateError, <TypeError | ValueError>)`, so it can be caught as the card, as the builtin or as the marker
* Error names: `VALIDATE_CALL_NOT_CALLABLE_ERROR`, `VALIDATE_CALL_INVALID_FLAG_ERROR`, `DECORATOR_INVALID_CHECK_ERROR`, `DECORATOR_INVALID_OVERRIDES_ERROR`, `DECORATOR_UNKNOWN_PARAMETER_ERROR`, `DECORATOR_OVERRIDE_EXCLUDED_ERROR`, `LOG_THIS_INVALID_EXCLUDE_ERROR`, `LOG_THIS_UNKNOWN_EXCLUDE_NAME_ERROR`

#### Documentation

* `docs/README_VALIDATE.md` (the entry point), `docs/README_EXCEPTIONS.md` (the marker and how to catch it) and `docs/validators/README_VALIDATORS.md` (what the eight validators have in common)

### 🐛 Fixed

* **`log_this` no longer writes a secret passed through `**kwargs` to the log.** `login(password="x")` on `def login(**credentials)` was logged in plain text because only parameter names were matched; the keys of the collected dict are masked too (`credentials={'password': ***}`), on a copy.
* **`validate_dataclass` accepts a field with `field(default_factory=...)` that the caller leaves out.** It used to reject the dataclass because the internal `<factory>` marker was validated as a value.
* **`validate_dataclass` accepts `InitVar[T]` fields**, validated as `T`; the decorator used to fail on the unsupported annotation.

### 📋 Improved

* **Documentation:** the main `README.md` follows the structure of the guide and lists every error name; the helper READMEs are updated for all of the above; the testing READMEs are named after their functions (`README_ASSERT_TYPE_CONTRACT.md`, ...) and `README_VALIDATE_STRING.md` is now `README_VALIDATE_STR.md`; the docstrings say that `length` together with `min_length` / `max_length` raises `ParamError` instead of being ignored
* **Tests:** the raiser tests pin the whole error card, the origin of every error is checked by a test, the structure of the package and its public names are tested, and the coverage is measured on the right package with `fail_under = 100`

---

## [0.4.2] - 2026-11-18

### 🔄 Changed

* **`assert_validate_wrapper` checks drift in both directions.** Until now it caught a parameter of
  the `*_rule` factory that is missing on the `validate_*` wrapper. The reverse, a parameter added to
  the wrapper and forgotten on the factory, passed unnoticed. A new subtest `signature_no_extra_params`
  reports it. The first parameter of the wrapper (the validated value) and `*args` / `**kwargs` are
  not counted.
* **`assert_validate_wrapper` checks the exception type.** An invalid value must raise an instance of
  the new `expected_exception_type` (default `ValidationError`), not just any exception, so a wrapper
  that fails with a native `TypeError` is caught. A wrapper that raises something else on purpose
  passes the expected type explicitly.
* **Failure messages**: the plain `assert` statements of `assert_validate_wrapper` now say what was
  expected. pytest does not rewrite the asserts of an installed package, so they failed with an empty
  text.

### ✨ Added

* **`assert_validate_wrapper(intro=...)`**: an optional prefix placed before the generated
  `[validate_func name] ` prefix of the subtest names (the old names are kept when it is empty).
* **`assert_type_contract(expected_description=...)`**: pins the text of `describe()` of the decomposed
  rule (passed on to `assert_rule_contract`). Without it only the generic contract is checked.

### 📋 Improved

* **Tests**: new tests for the drift check, the exception type, `intro` and `expected_description`.

---

## [0.4.1] - 2026-11-08

### 🐛 Fixed

* `validate_call` rejected a call that left out a parameter whose default is
  `inspect.Parameter.empty` (or `inspect.Signature.empty`) with
  `TypeError: missing a required argument`, although the function itself accepts such a call.
  `inspect` cannot tell this default from "no default", and the arguments were bound strictly
  before the function could run — even with the bypass switch (`_validate_call=False`), which
  is read only after the bind. The arguments are now bound partially: an omitted parameter of
  this kind is simply not validated, a passed one is validated as usual.
  * A really missing argument is still a `TypeError`, now raised by the function call itself,
    so its message is Python's own (`f() missing 1 required positional argument: 'b'`). When
    another argument is invalid at the same time, the `ParamError` of that argument can now
    come first.
  * Too many arguments and an unknown keyword are rejected exactly as before.
  * Known limit with `materialize_iterators=True`: a positional-only parameter placed *after*
    an omitted `empty`-default parameter cannot be passed on after the conversion.
* `validate_dataclass` had the same problem: constructing an instance without a field whose
  default is `inspect.Parameter.empty` failed with `TypeError: missing a required argument`.
  The constructor arguments are now bound partially as well; a really missing field is reported
  by the original `__init__`.
* `log_this` had the same problem whenever the entry level was enabled: a call that omitted a
  parameter with an `inspect.Parameter.empty` default failed inside the decorator before the
  function ran. The call is now bound partially, so the function runs and the call is logged
  without the omitted parameter.

### 📋 Improved

* Tests for parameters with an `inspect.Parameter.empty` / `inspect.Signature.empty` default
  (sync, async, bypass switch, `materialize_iterators`) and for the binding errors that must
  remain `TypeError`s.
* The same cases for `validate_dataclass` (omitted and passed `empty`-default fields, keyword-only
  dataclasses, missing and surplus arguments) and for `log_this` (sync, async, lazy failure
  record, missing and surplus arguments).

### 📚 Documentation

* `_DESIGN_NOTES` of `validate_call` (sections 4, 10 and 11) describe the partial binding and
  its known limit; the notes of `validate_dataclass` (section 9), `log_this` (section 10) and
  `should_validate` mention it too.

---

## [0.4.0] - 2026-11-07

### ⚠️ Breaking Changes

* **`*args: X` and `**kwargs: X` now annotate each item / value**, as in ordinary Python typing.
  Previously the rule built from `X` was applied to the whole tuple / dict, so such a parameter
  could not be written naturally and the only way out was a wrapper annotation such as
  `*args: tuple[X, ...]`. Code that uses that workaround must drop the wrapper
  (`*args: X`) — with the new behavior `tuple[X, ...]` would mean "every item is itself a tuple".
  Unannotated `*args` / `**kwargs` are still skipped, exactly as before.

### ✨ Added

* `validate_call(materialize_iterators=False)` — opt-in alternative to rejecting one-shot
  iterators. When `True`, a generator, `map`, `iter(...)` or similar passed to a parameter
  annotated `Iterable[T]` (also `Iterable[T] | None` and `Annotated[...]`) is consumed once and
  the function receives it as a `tuple`, so its items are still validated. Default behavior is
  unchanged: such iterators are rejected. Details:
  * only `Iterable[T]` parameters are converted — a plain `Iterable`, collections, and
    everything else pass through untouched, so a function that wants a lazy iterator keeps it;
  * with `_validate_call=False` nothing is converted;
  * enabling the flag when no validated parameter is annotated `Iterable[T]` raises a
    `ParamError` (`VALIDATE_CALL_NO_ITERABLE_PARAM_ERROR`), so the flag can never silently do
    nothing.
* `validate_call` and `validate_dataclass` resolve **string annotations** before building rules:
  `x: "int"`, references nested in generics (`list["Node"]`), and whole modules using
  `from __future__ import annotations`. Annotations that are already real objects are never
  touched, so existing code behaves exactly as before. This also applies to `Iterable[T]`
  detection for `materialize_iterators` and to the per-call bypass switch, which is recognized
  whether `_validate_call: bool` is written as an object or as a string.
* **Forward references.** A name that does not exist yet when the decorator runs — a method
  annotated with its own class, a dataclass field typed with the class itself (`parent: Node | None`),
  a class defined further down the module — no longer fails. The rules of that function are built
  on its first call and cached; configuration errors of that one function (for example a `check`
  entry without a rule) are then reported on that first call instead of when the decorator is
  applied. Everything that can be resolved immediately keeps failing at decoration time.
* A name that is still missing at that point (a class defined inside another function, an import
  only under `TYPE_CHECKING`, a typo) raises a structured `ParamError`
  (`VALIDATE_CALL_UNRESOLVABLE_ANNOTATION_ERROR`) naming the function, with the original
  `NameError` attached as the cause. An annotation that can never be evaluated (invalid syntax)
  is reported immediately, when the decorator is applied.
* Internal helpers in `validate_call/_helpers/`: `resolve_parameter_annotation`,
  `find_iterable_parameters`, `materialize_iterator_arguments`, `needs_annotation_resolution`,
  `resolve_signature`, `lazy_signature_state`; and the diagnostic helpers
  `raise_no_iterable_parameter` and `raise_unresolvable_annotation` in
  `validate_call/_validations/` — each with its own test.

### 🐛 Fixed

* `validate_call` validated variadic parameters against the whole `args` tuple / `kwargs` dict
  instead of each item, so `*args: int` or `*sources: A | B` always failed.
* In a module with `from __future__ import annotations` (or with any string annotation),
  `validate_call` and `validate_dataclass` failed when the decorator was applied with
  `Annotation '...' is not a recognized type or typing construct`.

### 🔄 Changed

* Project tooling: `setuptools>=77.0.3` in `[build-system]`, `pytest-cov` added to the `dev`
  extra, coverage configuration and `-rs` in pytest options; a tests status badge in the README.

### 📋 Improved

* Test suite for `validate_call` and its helpers extended: variadic parameters, default
  `Iterable[T]` rejection, `materialize_iterators` (sync and async), the decoration-time guard,
  and two test modules that use `from __future__ import annotations` themselves
  (`validate_call`, `validate_dataclass`), covering forward references, self-referencing classes,
  async functions and failure cases.
* Tests for every previously unexercised constraint parameter of `float_rule`, `integer_rule`,
  `number_rule`, `string_rule` and `type_rule`, plus the remaining `log_this` and
  `validate_dataclass` branches; coverage is now measured.

### 📚 Documentation

* `README_DECORATORS.md` documents variadic parameters, `materialize_iterators`, and string
  annotations with forward references for both decorators; the main README mentions them.
  `_DESIGN_NOTES` of `validate_call`, `validate_dataclass` and the new helpers updated.

---

## [0.3.1] - 2026-10-13

### 🔄 Changed

* Requires `simplibs-rules>=0.4.0`. `validate_call` / `validate_dataclass` with an
  `Iterable[T]` annotation now reject generators and other one-shot iterators instead of
  consuming them.

### 📚 Documentation

* `README_DECORATORS.md`: documented the one-shot iterator behavior and corrected the name
  of the per-call bypass parameter (`_validate_call`).

---

## [0.3.0] - 2026-10-12

### ⚠️ Breaking Changes

* **`log_this` now shortens large values by default.** Arguments and results are rendered
  with at most `max_items=10` items per container (nested ones included) and a total count,
  e.g. `[a, b, ...] (48213 items)`; long strings and objects are cut at 200 characters.
  Previously the full `repr` was logged. Pass `max_items=None` to restore the old behavior.
* The success record now logs the already-rendered result (`"%s(%s) returned %s in %.4fs"`
  instead of `%r`). Code or tests matching the raw log arguments of that record are affected.

### ✨ Added

* `log_this(max_items=10)` — limits how many items of a container are logged; `None` disables
  the limit. An invalid value (not `None` or a positive integer) raises `ValueError` when the
  decorator is applied.
* Internal helper `build_repr_func`, plus an optional `repr_func` argument on
  `format_bound_arguments` and `log_success` (default `repr`, so direct callers are unaffected).

### 📋 Improved

* **`log_this` formats nothing when nothing would be logged.** If neither the entry/success
  level nor ERROR is enabled, the function is called directly. If only ERROR is enabled, the
  call signature is built lazily, only when the call raises — it then reflects the arguments at
  failure time. A failure record never raises: unrenderable arguments are logged as
  `<arguments unavailable>` and the original exception propagates unchanged.
* A failing `__repr__` of an argument or result can no longer break the decorated call.

### 📚 Documentation

* `README_DECORATORS.md` describes `max_items` and the no-cost-when-disabled behavior;
  `_DESIGN_NOTES` of `log_this` and its helpers updated.

---

## [0.2.1] - 2026-09-24

### 📋 Improved

#### Testing Utils (`simplibs.validate.testing`)

* **Enhanced Contract Assertions for `Sequence` Inputs in `assert_type_contract`**:
  * Updated type annotations and parameter passing for `expected_error_name` and `expected_exception_type` to accept index-matched `Sequence` instances (or `Sequence[... | None]`).
  * Aligned `assert_type_contract` with `simplibs-rules` (v0.2.2) to support multi-error types where different invalid inputs trigger distinct underlying diagnostic error names or exception types.

---

## [0.2.0] - 2026-09-23

### ⚠️ Breaking Changes

* **Rule engine extracted into `simplibs-rules`**: the `Rule` base class, every
  container rule (`AllOf`, `AnyOf`, `NoneOf`, `Not`, `ForEach`, `Compose`), every
  predicate package (`arithmetic`, `checkers`, `collections`, `comparisons`,
  `introspection`, `logic`, `numeric`, `strings`), the snake-case shortcuts and
  `rule_class`/`rules` namespaces, and the whole annotation-decomposition engine
  (`IsTyping`, `build_typing_rule`, `IsAny`, `is_supported_annotation`,
  `get_supported_origins`) no longer live in `simplibs-validate` — they've moved to the
  new standalone [`simplibs-rules`](https://pypi.org/project/simplibs-rules/) library,
  now a core dependency of this package. Import them from `simplibs.rules` instead of
  `simplibs.validate`.
* **Testing utilities narrowed accordingly**: `assert_rule_contract` and its atomic
  assertions (`assert_rule_is_valid`, `assert_rule_validate`,
  `assert_rule_build_exception`, `assert_rule_raise_invalid`, `assert_rule_param_error`)
  moved to `simplibs-rules` — they test the `Rule` contract itself, not anything
  specific to this library.

### ✨ Added

* **Type Testing Utilities (`testing/`)**:
  * `assert_type_contract`: master orchestrator utility that verifies an annotated type's
    contract, ensuring both its underlying rule decomposition and its integration with
    `@validate_call` work properly against valid and invalid inputs.
  * `assert_type_validate_call_integration`: specialized integration assertion testing
    a type's execution when passed directly through `@validate_call`.

### 🔄 Changed

* **Why the split**: the atomic rule engine and its annotation-decomposition machinery
  are genuinely independent of the validation entry point, wrappers, and decorators
  this library builds on top of them — other tools may want the rules without the
  `validate_call`/`validate_dataclass` layer, or vice versa. Separating them into their
  own library keeps each dependency honest and each package's surface focused on one
  job, rather than one growing package doing all of it.
* `simplibs-validate`'s own surface is now focused on: the `validate()` entry point;
  `raise_invalid()`; the specialized validators (`*_rule` composers and their
  `validate_*` wrappers); tools (`validate_call`/`validate_dataclass`/`override_rules`/
  `validated_type`/`log_this`); and testing utilities (`assert_validate_wrapper`,
  `assert_type_contract`, `assert_type_validate_call_integration`).
* `simplibs-validate` now depends on `simplibs-rules` for the `Rule` contract,
  predicates, and typing-decomposition engine that `validate_call`/`validate_dataclass`
  still rely on internally.

### 📋 Improved

* **Documentation**: main README rewritten to reflect the split, with a two-layer
  architecture diagram (`simplibs-rules` → `validate()` → validators/tools) replacing
  the previous three-layer, single-library one, and cross-links to `simplibs-rules`
  throughout.

---

## [0.1.0] - 2026-09-08

### ✨ Added

#### Core Functions

* `validate(value, rule, *, value_name=None, context=None, return_bool=False, return_value=False)` — universal validation entry point, accepting either a `Rule` instance or a plain callable predicate
* `raise_invalid(value, rule, *, value_name=None, context=None)` — unconditional diagnostic-exception dispatcher for code paths that have already determined a value is invalid, without re-evaluating the rule

#### `Rule` — Base Class

* Abstract `is_valid(value)` / `build_exception(value, value_name, context)` contract every rule implements
* `validate(...)` — the full return-mode interface (raise / `True`/`False` / value)
* `__call__` — predicate shorthand (`rule(value)`)
* Operator-based composition: `|` (`AnyOf`), `&` (`AllOf`), `~` (`Not`), including reflected (`__ror__`/`__rand__`) support for plain callables on the left-hand side
* `annotated(type_)` — bridges any `Rule` directly into `typing.Annotated[type_, self]`

#### Container Rules (`rules/containers/`)

* `AllOf`, `AnyOf`, `NoneOf` — variadic composition (all/any/none of the given rules), with automatic flattening of same-type nested instances from operator chaining
* `Not` — single-rule negation
* `ForEach` — per-item validation over an iterable, with per-index failure diagnostics
* `Compose` — transform-then-validate, for normalize-before-check patterns

#### Predicate Rules (`rules/predicates/`)

* **Arithmetic**: `CloseTo`, `DivisibleBy`, `HasRemainder`
* **Checkers**: `IsNone`, `IsTrue`, `IsFalse` (identity-based), `IsEmpty`, `NotEmpty`
* **Collections**: `AllUnique`, `HasItem`, `HasKey`, `HasKeys`, `IsContainer`, `IsSubsetOf`, `IsSupersetOf`
* **Comparisons**: `Equals`, `NotEquals`, `GreaterThan`, `GreaterOrEqual`, `LessThan`, `LessOrEqual`, `InRange` (configurable bound inclusivity)
* **Introspection**: `IsInstance`, `IsType`, `IsSubclass`, `IsDataclass`, `IsCallable`, `IsHashable`, `IsIterable`, `HasAttribute`, `HasLength`
* **Logic**: `Is`, `IsNot` (identity), `IsIn`, `NotIn` (membership, with optional `strict` type-exact matching), `UserRule` (wraps an arbitrary callable predicate, with constructor-time arity validation)
* **Numeric**: `IsBool`, `IsInteger`, `IsFloat`, `IsDecimal`, `IsNumber`, `IsPrimitiveNumber`, `IsZero`, `IsNan`, `IsInfinity`, `IsPi` — booleans consistently excluded from every "real number" check
* **Strings**: `IsString`, `Contains`, `IsSubstringOf`, `StartsWith`, `EndsWith`, `Regex`, `IsBlank`, `NotBlank`

#### Snake-Case Shortcuts & Namespaces

* A pre-instantiated or class-level snake_case shortcut for every built-in rule (e.g. `is_integer`, `greater_than`, `regex`), fully interchangeable with and composable alongside the class form
* `rule_class` — `SimpleNamespace` exposing every concrete `Rule` subclass under its original class name, for `isinstance` checks, subclassing, and programmatic construction
* `rules` — `SimpleNamespace` exposing every public shortcut, functionally equivalent to direct imports

#### Annotation-Driven Validation (`rules/typing/`)

* `IsTyping(annotation)` — recursively decomposes an arbitrary type annotation into a composed `Rule` tree, built once at construction
* `build_typing_rule(annotation)` — the recursive dispatcher underlying `IsTyping`, also used directly by `validate_call`/`validate_dataclass`
* `IsAny` — the structural counterpart to `typing.Any` within the decomposition tree
* A dispatch table (`ORIGIN_TABLE`) and a family of per-process builders covering: element collections (`list`/`set`/`frozenset`/`Iterable`/`Sequence`/`Collection`), key-value mappings (`dict`/`Mapping`/`MutableMapping`), homogeneous and fixed-length tuples, unions (`Union`/`X | Y`, including `Optional` for free), `Literal` (with strict type-exact matching), `Type`/`type` (including `Union` and `Any` bases), `Callable`, and `Annotated` metadata unpacking
* Support for both modern (`collections.abc`) and legacy (`typing.List`, `typing.Dict`, ...) annotation spellings
* `NewType` unwrapping and direct use of a `Rule` instance as an annotation, both handled transparently by `build_typing_rule`
* `is_supported_annotation(annotation)` / `get_supported_origins()` — read-only introspection helpers for what the decomposition engine currently supports

#### Specialized Validators (`validators/`)

* `*_rule(...)` composers — `boolean_rule`, `container_rule`, `float_rule`, `integer_rule`, `mapping_rule`, `number_rule`, `string_rule`, `type_rule` — each building a single composed `Rule` from a flat set of optional keyword constraints
* `validate_*(value, ...)` — matching thin wrappers (`validate_bool`, `validate_container`, `validate_float`, `validate_int`, `validate_mapping`, `validate_number`, `validate_string`, `validate_type`) composing their `*_rule` and delegating straight to `Rule.validate(...)`

#### Tools (`tools/`)

* `validate_call` — decorator validating a function's arguments (and, opt-in, its return value) against its own type annotations on every call; supports selective validation (`check`), extra per-parameter constraints (`overrides`), and a reserved per-call `validate: bool` bypass parameter; fully signature-preserving via `@overload` + `ParamSpec`; native `async def` support
* `validate_dataclass` — the `@dataclass` counterpart, validating every field against its own annotation before any field is assigned (safe for frozen dataclasses), reusing `validate_call`'s own per-parameter rule compiler
* `validated_type(type_, *rules)` — names a reusable `Annotated[type_, *rules]` combination for use across multiple annotations
* `override_rules(**rules)` — batch-builds a parameter-name → `Rule` mapping for `overrides=`, from keyword arguments
* `log_this` — decorator giving any function (sync or `async`) entry/exit/timing/exception logging through the caller's own `logging` configuration, with argument masking (`exclude`), optional result/exception suppression, and zero imposed logging setup

#### Exceptions

* `ValidateError` — single root exception for the library, built on `simplibs.exception.SimpleException`, producing structured diagnostic cards (`expected`/`problem`/`how_to_fix`) instead of bare tracebacks
* `ParamError` — developer-error subclass, raised for invalid rule construction or decorator configuration
* `ValidationError` — runtime-error subclass, raised when an actual value fails a rule
* Every rule's diagnostic card is independently constructible (`build_exception`) and raisable (`validate`/`raise_invalid`)

#### Testing Utilities (`testing/`)

* `assert_rule_contract` — master facade running the full deterministic `Rule` contract battery: `is_valid`/`__call__`, the `validate()` return-mode matrix, `build_exception()`'s diagnostic-card contract, plus optional constructor `ParamError` and `raise_invalid()` consistency checks
* `assert_rule_is_valid`, `assert_rule_validate`, `assert_rule_build_exception`, `assert_rule_raise_invalid`, `assert_rule_param_error` — the atomic assertions `assert_rule_contract` composes, each independently usable
* `assert_validate_wrapper` — verifies a `validate_*` wrapper correctly mirrors and delegates to its underlying `*_rule` factory

#### Documentation

* Full reference documentation for the `Rule` base class, every rule package, the typing-decomposition engine and its builders, every specialized validator, every tool, and the testing utilities
* Complete rule quick-reference tables (class / shortcut / call signature) in the main README

#### Dependencies

* `simplibs-exception` — structured exception framework underlying `ValidateError`
* `simplibs-sentinels` — sentinel values (`UNSET`) for distinguishing unset arguments from `None` (e.g. `mapping_rule`'s `has_key`)

---

## Legend

* 🔄 **Changed** — modifications to existing functionality
* ✨ **Added** — new features and components
* 🐛 **Fixed** — bug fixes
* 📋 **Improved** — enhancements to existing features
* ⚠️ **Deprecated** — deprecated functionality (not used yet in this project)
* 🗑️ **Removed** — removed functionality (not used yet in this project)