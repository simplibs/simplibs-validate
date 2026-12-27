# 🎀 `validate/decorators` — Validation Built Into the Definition

The three decorators of the library. `validate_call` and `validate_dataclass` validate a function or a dataclass from its own
type annotations, and `log_this` logs a call without imposing any logging configuration. They are independent of one another:
`log_this` observes and records, it never checks or enforces anything.

```python
from simplibs.validate import log_this, validate_call, validate_dataclass, unwrap_call_decorators, get_call_decorator_settings
```

## A note on the options being validated

A validation library should not accept a wrong setting in silence, so the options of the decorators are checked **when the decorator is
applied**: `check`, `overrides`, `exclude` and the flags must have the right shape, every name must belong to a real parameter, and an
override for a parameter that `check` leaves out is refused. A misspelled name is therefore an error at import time, not a check that
never runs. The errors are listed at the end of this page.

---

## 🧭 Table of Contents

* [`validate_call`](#validate_call)
* [`validate_dataclass`](#validate_dataclass)
* [Marking errors with `exception`](#marking-errors-with-exception)
* [`log_this`](#log_this)
* [`unwrap_call_decorators`](#unwrap_call_decorators)
* [`get_call_decorator_settings`](#get_call_decorator_settings)
* [Errors of this package](#errors-of-this-package)

[⬅️ Back to main README](../../README.md#-decorators--validation-built-into-the-definition)

---

### `validate_call`

A decorator that validates a function's arguments — and optionally its return value —
against the function's own type annotations, on every call. This is the main way
`simplibs-validate` attaches itself to ordinary functions: annotate the parameters
however you'd normally write type hints, and `@validate_call` enforces them at
runtime, using the exact same annotation-decomposition machinery `IsTyping` provides.

**What it accepts as an annotation.** Anything `build_typing_rule` understands: a
plain type (`int`, `str`), a typing generic (`list[int]`, `dict[str, int]`), a union
(`int | None`), a `Rule` instance used directly (`x: is_integer`), or an
`Annotated[...]` construct carrying `Rule`/callable metadata (typically built via
`validated_type`). Parameters with no annotation at all are simply skipped, unless
they're named in `overrides`.

**String annotations and forward references.** Annotations written as strings — by hand
(`x: "int"`) or all at once by `from __future__ import annotations` — are resolved before any
rule is built, so they behave exactly like the real types, including references nested in
generics (`list["Node"]`). A name that does not exist yet when the decorator runs (a method
annotated with its own class, a class defined further down the module) is not an error: the
rules for that function are built on its first call and kept from then on. The one consequence
is that configuration mistakes of *that* function (for example a `check` entry without a rule)
are reported on its first call instead of at decoration. A name that is still missing at that
point — a class defined inside another function, or one imported only under `TYPE_CHECKING` —
raises a `ParamError` naming the function, with the original `NameError` attached. Annotations
that are already real objects are never touched, and the `_validate_call: bool` switch below is
recognized whether its annotation is written as an object or as a string.

**Variadic parameters.** For `*args: X` and `**kwargs: X`, the annotation describes each
individual item or value, exactly as in ordinary Python typing — so
`*sources: inspect.Parameter | Callable` simply means that every positional argument must be
one of those, with no `tuple[...]` wrapper (and no forced bare `*`) needed to satisfy either
the validator or your type checker. Internally the annotation becomes `tuple[X, ...]` /
`dict[str, X]` before the rule is built. An entry in `overrides` for such a parameter applies
to the *whole* tuple or dict — the value the function body sees — which is what makes
collection-level rules such as "at least one argument" (`HasLength(min_length=1)`) possible;
per-item rules go inside `ForEach(...)`. Unannotated `*args` / `**kwargs` are skipped like any
other unannotated parameter.

**One-shot iterators.** An `Iterable[T]` annotation checks the value item by item, which
would consume a generator, so it is **rejected** with a clear error rather than passed on
exhausted. To accept a generator without checking its items, annotate plain `Iterable` (it is
passed on lazily and untouched); to have its items checked, pass a `list`/`tuple`/`set` (or
annotate `Collection[T]`).

If you want to accept generators *and* have their items checked, opt in with
`@validate_call(materialize_iterators=True)`. A one-shot iterator passed to an `Iterable[T]`
parameter (also `Iterable[T] | None`, or inside `Annotated[...]`) is then consumed once,
validated, and handed to the function as a `tuple`. Because the default stays "reject", the
conversion always happens by your explicit choice and never silently. Worth knowing:

* only parameters annotated `Iterable[T]` are converted — a plain `Iterable` stays lazy, and
  lists, sets, ranges and other re-iterable values are passed through unchanged;
* with `_validate_call=False` nothing is validated and nothing is converted;
* an infinite or very large generator will hang or fill memory, as with any `tuple(...)`;
* the flag on a function with no `Iterable[T]` parameter to act on (for example because
  `check` excludes it) raises a `ParamError` when the decorator is applied;
* not covered: `Iterable[T]` nested inside another annotation (`list[Iterable[int]]`),
  `*xs: Iterable[int]`, and string (forward-reference) annotations.

**Two ways to apply it.** As a bare decorator (`@validate_call`), or called with
keyword arguments (`@validate_call(check=..., overrides=..., check_return=..., materialize_iterators=..., exception=...)`) —
both forms produce a function whose full original signature (parameter names, types,
return type) remains visible to IDEs and type checkers, not a generic
`(*args, **kwargs)`.

**The options are checked when the decorator is applied.** `check` must be a tuple, list, set or frozenset of names (a plain string is
refused: it would be searched as a text), and `overrides` must be a dict of names to rules or predicates. `check_return` and
`materialize_iterators` must be real bools: a text such as `"no"` is truthy and used to switch the option on. Every name in `check` and in
`overrides` must be a parameter of the function, and a misspelled one is an error that suggests the closest real name instead of a check that
silently never runs. An override for a parameter that `check` leaves out is an error too, because it could never run, and
`validate_call(42)` (something that is not callable) is refused with a clear error.

**Selective validation with `check`.** By default every annotated parameter is
validated. Passing `check=("x", "y")` restricts validation to just those named
parameters — every other parameter, annotated or not, is left alone. If a name in
`check` has neither an annotation nor a matching entry in `overrides`, that's treated
as a mistake and raised immediately when the decorator is applied (not on first call)
— a parameter explicitly asked to be checked but with nothing to check it against
would otherwise silently validate nothing, which is worse than an upfront error.

**Adding extra rules with `overrides`.** `overrides` supplies additional `Rule`/
callable constraints per parameter name, combined with whatever the parameter's own
annotation already establishes — never replacing it. This is how you add a business
rule (e.g. "must be one of our known statuses") without cluttering the function
signature itself, or add a constraint to a parameter that has no type annotation at
all. `override_rules(...)` (see below) is the recommended way to build this mapping
when several parameters need overrides at once.

**Validating the return value with `check_return`.** Off by default — a return
annotation is often more aspirational than authoritative, so turning this on
unconditionally for every annotated function would be surprising. Setting
`check_return=True` validates the return value against the function's `->` annotation
after the function runs; if the function has no return annotation at all,
`check_return=True` is treated as a mistake and raised at decoration time, the same
way an unchecked `check` entry is.

**Skipping validation per call with a `_validate_call` parameter.** If the decorated
function itself declares a parameter literally named `_validate_call` (with no annotation,
or an explicit `bool` annotation), its value at call time acts as a bypass switch:
passing `_validate_call=False` skips every check — both parameters and return value — for
that one call, while the function's own logic still runs normally. This exists for
functions that are sometimes called directly (where validation is wanted) and
sometimes called from code that has already validated the same data upstream (where
re-validating would just be wasted work). Functions that don't declare this parameter
always validate — the bypass is opt-in per function, never assumed, and the
`_validate_call` parameter itself is passed through to the function body unchanged, so the
function can inspect or forward it if it wants to. In the records of [`log_this`](#log_this) it appears only when it is
switched off.

**Works on `async def` functions too**, with no change in how you write your
annotations. Parameters are still validated synchronously, before the function runs
— validation never needs to wait on anything. The return value, however, is only
validated *after* being awaited, so `check_return=True` checks the function's actual
resolved result, not an unstarted coroutine object.

---

### `validate_dataclass`

The `@dataclass`-specific counterpart to `validate_call`: validates every field of a
dataclass against its own field annotation, every time an instance is constructed.

```python
@validate_dataclass
@dataclass
class User:
    name: str
    age: Annotated[int, greater_than(0)]
```

**Why this needs to be a separate decorator.** `validate_call` already works
perfectly well on an ordinary, hand-written `__init__` — there's no gap there. The
gap is specifically `@dataclass`, which *generates* `__init__` itself; at the point
you write the class body, there's no `__init__` yet for `validate_call` to wrap.
`validate_dataclass` is applied *above* `@dataclass` in the decorator stack
(decorators apply bottom-up, so `@dataclass` must run first) and wraps the `__init__`
that `@dataclass` just generated. Applying it to something that isn't a dataclass yet
— wrong decorator order, or simply forgetting `@dataclass` — is caught immediately and
reported clearly, rather than failing confusingly somewhere inside rule compilation.

**Same field-rule logic as `validate_call`.** A dataclass-generated `__init__` has
exactly one parameter per field, each carrying that field's own annotation —
structurally identical, from this decorator's point of view, to any other function
signature. No separate rule-building logic exists for dataclasses; the same
per-parameter compiler `validate_call` uses is reused unchanged. `check` and
`overrides` work exactly as they do for `validate_call`, scoped to field names instead
of parameter names.

**`default_factory` and `InitVar`.** A field declared with `field(default_factory=...)` that the caller leaves out is not validated: the
generated `__init__` still holds an internal marker for it and builds the real value only afterwards. A value the caller does pass is
validated like any other, and an ordinary default (`count: int = "zero"`) is a real value and is validated too. A field annotated
`InitVar[T]` is an argument of `__init__` that is never stored, and it is validated as `T`. The same input checks as in `validate_call`
apply to `check` and `overrides`.

**String annotations and forward references** work as in `validate_call`: with
`from __future__ import annotations`, or when a field is typed with the class itself
(`parent: Node | None`) or with a class defined further down, the rules are built when the
first instance is constructed and reused afterwards.

**Validates before any field is assigned.** The wrapped `__init__` checks every
constructor argument *before* calling the original `__init__` that actually assigns
values onto `self`. This matters most for frozen dataclasses: if validation fails, no
field is ever set — the instance never exists in a partially-valid state. It also
means any custom `__post_init__` you've written keeps working exactly as before,
since it's called from inside the original `__init__` this decorator wraps, not
replaced or bypassed.

**No return-value equivalent.** A dataclass's `__init__` always returns `None`, so
there's no `check_return` option here — it isn't a missing feature, just a fact about
what `__init__` is.

---

### Marking errors with `exception`

A library that validates its inputs with these decorators can let its users catch those failures with the library's own class.
Pass it as `exception`, to `validate_call` or to `validate_dataclass`:

```python
from simplibs.validate import validate_call


class SignatureError(Exception):
    """Marks every exception raised by this library."""


@validate_call(exception=SignatureError)
def create_signature(name: str) -> None:
    ...


try:
    create_signature(123)
except SignatureError as error:
    print(isinstance(error, TypeError))               # -> True
```

The raised error is the same `ValidationError` with the same report, and it is also an instance of the given class. A tuple adds
several classes at once. The marked error survives `pickle`, provided your class can be imported. Without `exception` nothing changes.

**What is marked:** a failed argument, field or return value, in sync and async functions.

**What is not marked:**

* errors of the decorator's configuration (they carry `SimplibsValidateError`);
* exceptions raised by the function, `__init__` or `__post_init__` themselves, and Python's own `TypeError` for a missing argument;
* a custom rule that raises something other than a `SimpleException`, for example a plain `ValueError`.

**Allowed values:** an exception class derived from `Exception`, a non-empty tuple of them, or `None`. `OSError`, `ExceptionGroup` and their subclasses
cannot be combined with the `TypeError` / `ValueError` of a validation error, so they are refused. Everything is checked when the
decorator is applied.

**Write it at the decorator.** Pre-filling it with `functools.partial` works at run time, but type checkers lose the signature of
the decorated function.

---

### `log_this`

A decorator that gives any function entry/exit/timing/exception logging, without
requiring the function to contain any logging code of its own, and without this
decorator ever deciding *where* those logs end up — that remains entirely up to your
own application's `logging` configuration. `log_this` is entirely independent of the
validation decorators above; it observes and records, it never checks or enforces
anything.

```python
@log_this()
def process_order(order_id: int) -> dict: ...
```

**What gets logged, and when.** Before the function runs, a record is emitted showing
the function's qualified name and its call arguments. After the function completes
successfully, a second record shows the elapsed time and (unless disabled) the return
value. If the function raises, that's logged too — at `ERROR` level, with a full
traceback (without messages when `exclude` is set, see below) — immediately before the same exception is re-raised completely unchanged;
`log_this` never swallows or replaces an exception, it only observes it on its way
past.

**The `_validate_call` switch** of `validate_call` (see above) is not part of the logged call while it is `True`. A call with
`_validate_call=False` shows it, so the log tells that the arguments were not checked. A parameter of that name with another
annotation than `bool` is ordinary data and is logged.

**Where the logs actually go.** Every record is emitted through
`logging.getLogger(<the decorated function's own module>)` — exactly as if the
function's own module had called `logging.getLogger(__name__)` itself. This is what
lets `log_this` blend into whatever logging setup your application already has,
without needing any `simplibs`-specific configuration step; if your application hasn't
configured logging at all, these records are simply discarded, the same as any other
unconfigured logger in Python.

**Nothing is logged at a surprising level by default.** The entry/success records
default to `DEBUG` — a successful call is a debugging detail worth having available,
not something that should show up unprompted in a typical production log
configuration (which commonly filters below `INFO`). Pass `level=logging.INFO` (or
any other level) explicitly if you want these visible by default.

**Large values are shortened by default.** A decorated function that receives or returns
a big collection — say a list of 50 000 paths — would otherwise write all of it into the
log on every call. `log_this` therefore shows at most 10 items per container (nested ones
included; a dict keeps the order of its items) and states the total, e.g. `[PosixPath('a.py'), PosixPath('b.py'), ...] (48213 items)`;
very long strings and objects are cut at 200 characters, so ordinary values such as paths
or short strings are never touched. The decorated function's real arguments and return
value are never modified — only what is written to the log. Use `max_items` to change the
limit, or `max_items=None` to log everything.

**Costs almost nothing when it isn't logging.** If the entry/success level is disabled
(the default `DEBUG` under a production logger filtering at `INFO`), `log_this` formats
nothing: no argument binding, no `repr`. The call signature for a failure record is built
only when the call actually raises, and describes the arguments as they are at that moment.

**What you can adjust.** `exclude` (a tuple or list of names) masks named parameters (replacing their value with
`***` in the logged call signature) — the one setting genuinely worth knowing about
for anything touching secrets or credentials; a masked value is never even rendered. Because an exception message often quotes
the value, a non-empty `exclude` also changes the failure record: it holds the places in the code and the exception classes, but no
message and no `exc_info`. The exception itself reaches the caller unchanged, so code that logs it on its own logs its message too.
The return value is not covered by `exclude`, use `log_result=False` for a sensitive one. It reaches into `**kwargs` as well:
`login(password="x")` on `def login(**credentials)` is logged as `credentials={'password': ***}`, on a copy, so the caller's dict is never
touched. Only the top level of `**kwargs` is searched; a secret nested deeper needs `log_result=False` or a masked parameter. For a function
without `**kwargs` a name that is not a parameter is an error when the decorator is applied (a misspelled name would mask nothing), and a
plain string is refused.
`max_items` (default `10`) limits how many items of a container are shown in arguments and
result, `None` disables the limit. `log_result=False` omits the return value from the
success record, useful when it is sensitive, without losing the timing information.
`log_exceptions=False` turns off the failure record entirely (the exception itself is
still always re-raised, regardless). `logger=` lets you supply your own `Logger`
instance instead of the automatically derived one, for the rare case you want several
decorated functions sharing one logger.

**Works on `async def` functions too.** The timing and logging wrap around the actual
`await`, not just the moment the coroutine object is created — so elapsed time and the
logged result reflect the function's real execution, not an instantaneous, empty
measurement.

---

### `unwrap_call_decorators`

Returns a function or method without its `@validate_call` and `@log_this` layers. It is meant for code that wraps functions in its own
validation or logging and does not want either to happen twice.

```python
@log_this
@validate_call
def add(a: int, b: int) -> int:
    return a + b

raw = unwrap_call_decorators(add)   # the plain `add`
```

* The layers are removed in any order and depth.
* A decorator of your own is kept, and it is a boundary: the layers below it stay.
* A bound method (also a `classmethod` reached through its class) stays bound, and an `async` function stays `async`.
* When there is nothing to remove, you get back the very object you passed in.
* The **settings** of the removed layers (`check`, `overrides`, `level`, `exclude`, `logger`, ...) are dropped with them. To keep them, read them first with
  [`get_call_decorator_settings`](#get_call_decorator_settings).
* `validate_dataclass` is not affected.

**The decorators on their own remove less.** `validate_call` and `log_this` replace only their own layers, and only the outermost ones,
so `validate_call(f)`, where `f` carries `@log_this` above `@validate_call`, validates twice.

---

### `get_call_decorator_settings`

Returns the options of the `validate_call` and `log_this` layers of a function or method, so that code which replaces those layers
can keep what the user asked for.

```python
@log_this(exclude=("password",))
@validate_call(overrides={"age": lambda v: v >= 18})
def register(age: int, password: str) -> None: ...

settings = get_call_decorator_settings(register)   # read first
raw = unwrap_call_decorators(register)             # then unwrap

if settings.validate_call is not None:
    raw = validate_call(raw, **settings.validate_call)
if settings.log_this is not None:
    raw = log_this(raw, **settings.log_this)
```

* The result is a `CallDecoratorSettings` with the fields `validate_call` and `log_this`. A field is `None` when there is no such
  layer, otherwise a dict of all keyword options of that decorator.
* It reads exactly the layers that `unwrap_call_decorators` removes; a decorator of your own is a boundary for both.
* With several layers of one kind, the outermost one wins.
* The order of the two decorators is not reported: the code that rebuilds them chooses it.
* `check`, `overrides` and `exclude` name parameters of the original function. If you split the parameters among several functions,
  split these settings too.

---

### Errors of this package

| Error name | Class | Wraps | Raised when |
|------------|-------|-------|-------------|
| `VALIDATE_CALL_NOT_CALLABLE_ERROR` | `ParamError` | `TypeError` | `validate_call` is applied to something that is not callable |
| `VALIDATE_CALL_INVALID_FLAG_ERROR` | `ParamError` | `TypeError` | `check_return` or `materialize_iterators` is not a real `bool` |
| `VALIDATE_CALL_NO_RULE_FOR_PARAM_ERROR` | `ParamError` | `ValueError` | A parameter named in `check` has neither an annotation nor an override |
| `VALIDATE_CALL_NO_RULE_FOR_RETURN_ERROR` | `ParamError` | `ValueError` | `check_return=True` is set but the function has no return annotation |
| `VALIDATE_CALL_NO_ITERABLE_PARAM_ERROR` | `ParamError` | `ValueError` | `materialize_iterators=True` is set but no validated parameter is annotated `Iterable[T]` |
| `VALIDATE_CALL_UNRESOLVABLE_ANNOTATION_ERROR` | `ParamError` | `TypeError` | A string annotation cannot be evaluated when the function is first called |
| `VALIDATE_DATACLASS_NOT_A_DATACLASS_ERROR` | `ParamError` | `TypeError` | `validate_dataclass` is applied to a class that is not a dataclass |
| `DECORATOR_INVALID_CHECK_ERROR` | `ParamError` | `TypeError` | `check` is not a tuple, list, set or frozenset of strings (both decorators) |
| `DECORATOR_INVALID_OVERRIDES_ERROR` | `ParamError` | `TypeError` | `overrides` is not a dict of names to rules or predicates (both decorators) |
| `DECORATOR_INVALID_EXCEPTION_ERROR`         | `ParamError` | `TypeError`  | `exception` is not an exception class or a tuple of them, or is an `OSError` or an exception group (both decorators) |
| `DECORATOR_UNKNOWN_PARAMETER_ERROR` | `ParamError` | `ValueError` | `check` or `overrides` names a parameter that does not exist (both decorators) |
| `DECORATOR_OVERRIDE_EXCLUDED_ERROR` | `ParamError` | `ValueError` | An override belongs to a parameter that `check` leaves out (both decorators) |
| `LOG_THIS_INVALID_EXCLUDE_ERROR` | `ParamError` | `TypeError` | `exclude` is not a tuple, list, set or frozenset of strings |
| `LOG_THIS_UNKNOWN_EXCLUDE_NAME_ERROR` | `ParamError` | `ValueError` | `exclude` names a parameter that does not exist (a function without `**kwargs`) |
| `LOG_THIS_NOT_CALLABLE_ERROR` | `ParamError` | `TypeError` | `log_this` is applied to something that is not callable |
| `LOG_THIS_INVALID_LEVEL_ERROR` | `ParamError` | `TypeError` | `level` is not an `int` |
| `LOG_THIS_INVALID_FLAG_ERROR` | `ParamError` | `TypeError` | `log_result` or `log_exceptions` is not a real `bool` |
| `LOG_THIS_INVALID_LOGGER_ERROR` | `ParamError` | `TypeError` | `logger` lacks `isEnabledFor`, `log` or `error` |
| `LOG_THIS_INVALID_MAX_ITEMS_ERROR` | `ParamError` | `ValueError` | `max_items` is neither `None` nor a positive `int` |

Every one of them also carries the marker `SimplibsValidateError`.

---

[⬅️ Back to main README](../../README.md#-decorators--validation-built-into-the-definition)
