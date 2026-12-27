import dataclasses
import functools
import inspect
from typing import (
    Any,
    Callable,
    TypeVar,
    overload,
)
from simplibs.rules import Rule
# Outers
from ..validate_call import (
    compile_parameter_rules,
    lazy_signature_state,
    validate_value,
    verify_decorator_options,
    verify_exception_option,
)
# Inners
from ._helpers import find_factory_defaults, get_dataclass_context_string
from ._validations import raise_not_a_dataclass_error
# Annotations
C = TypeVar("C")


# ============================================================================
# Typing overloads — resolved at type-check time only, never executed.
# See validate_call's own design notes for the general @overload rationale;
# mirrored here for a class decorator instead of a function decorator.
# ============================================================================

@overload
def validate_dataclass(cls: type[C]) -> type[C]: ...


@overload
def validate_dataclass(
    cls: None = None,
    *,
    check: tuple[str, ...] | None = None,
    overrides: dict[str, Rule | Callable[[Any], bool]] | None = None,
    exception: type[Exception] | tuple[type[Exception], ...] | None = None,
) -> Callable[[type[C]], type[C]]: ...


# ============================================================================
# Actual implementation
# ============================================================================

def validate_dataclass(
    cls: type[C] | None = None,
    *,
    check: tuple[str, ...] | None = None,
    overrides: dict[str, Rule | Callable[[Any], bool]] | None = None,
    exception: type[Exception] | tuple[type[Exception], ...] | None = None,
) -> type[C] | Callable[[type[C]], type[C]]:
    """Validate every field of a dataclass against its own annotations,
    on every instance construction.

    Must be applied *above* @dataclasses.dataclass (decorators apply
    bottom-up, so @dataclass needs to have already generated __init__ by
    the time this decorator runs):

        @validate_dataclass
        @dataclass
        class User:
            name: str
            age: Annotated[int, greater_than(0)]

    Internally, this wraps the dataclass-generated __init__ using the
    exact same compile_parameter_rules machinery validate_call uses for
    ordinary functions — a dataclass's __init__ signature (one parameter
    per field, carrying that field's own annotation) is structurally
    identical to any other function's signature from that helper's point
    of view, so no separate rule-building logic exists here.

    Applying this decorator twice to the same class (directly, or
    indirectly via re-decoration in generated/derived code) is detected
    and short-circuited — see the design notes below.

    A field declared with `field(default_factory=...)` is not validated while
    the caller leaves it out (the factory builds the value); a value the caller
    passes is validated as usual. An `InitVar[T]` field is validated as `T`.

    Args:
        cls: The dataclass to wrap. Omit when using
            `@validate_dataclass(...)` with keyword arguments; present
            when used as bare `@validate_dataclass`.
        check: If given — a tuple (or list) of field names — only these
            fields are validated; every other annotated field is left
            unchecked. Every name listed here must be a field and must have
            either an annotation or an entry in `overrides` (checked at
            decoration time — see ParamError below).
        overrides: Extra Rule/callable predicates per field name (a dict),
            combined via AllOf with whatever the field's own annotation
            already produces. Every key must be a field and, when `check` is
            given, listed in it.

        exception: An exception class, or a tuple of them, that every failed
            field validation can also be caught as, typically the marker class
            of your library. The error keeps its own class and builtin. Errors
            of the configuration and errors of `__init__` or `__post_init__`
            themselves are not changed.

    Returns:
        The same class, with __init__ replaced by a validating wrapper.

    Raises:
        ParamError: If `cls` is not a dataclass, if `check` is not a collection
            of names or `overrides` is not a dict of name -> Rule/callable, if
            either names something that is not a field, if an override belongs
            to a field that `check` leaves out, or if `check` names a field that
            has neither an annotation nor an `overrides` entry, or if `exception`
            is not an exception class or a tuple of them.
    """
    verify_exception_option("validate_dataclass", exception)

    # 1. Support both @validate_dataclass and @validate_dataclass(...)
    if cls is None:
        return lambda c: validate_dataclass(c, check=check, overrides=overrides, exception=exception)

    # 2. Must already be a dataclass — see raise_not_a_dataclass_error
    if not dataclasses.is_dataclass(cls):
        raise_not_a_dataclass_error(cls)

    # 3. Guard against double-wrapping: if this class's __init__ was
    #    already wrapped by a previous @validate_dataclass application,
    #    peel that wrapper off before compiling new rules, so re-applying
    #    this decorator never stacks two independent validating layers.
    #    Only a layer whose marker points at itself is ours: a foreign decorator
    #    using functools.wraps copies the marker, which then points elsewhere.
    original_init = cls.__init__
    while True:
        marker = getattr(original_init, "_is_validate_dataclass_wrapper", False)
        if marker is not True and marker is not original_init:
            break
        next_layer = getattr(original_init, "__wrapped__", None)
        if next_layer is None:
            break
        original_init = next_layer

    # 4. Compile every field's Rule once, at decoration time — reusing
    #    validate_call's own per-parameter compiler unchanged. Binding uses the
    #    plain signature; rules are built from the resolved one — at decoration
    #    time when every annotation resolves, otherwise on the first construction
    #    (a field may be annotated with the class itself or with a later class)
    signature = inspect.signature(original_init)
    verify_decorator_options("validate_dataclass", original_init, signature, check=check, overrides=overrides)
    # Copied, because the rules may be built later (first instance)
    check = None if check is None else tuple(check)
    overrides = None if overrides is None else dict(overrides)

    factory_fields = find_factory_defaults(cls)
    get_compiled = lazy_signature_state(
        original_init,
        lambda resolved: compile_parameter_rules(
            original_init, resolved, check=check, overrides=overrides or {}
        ),
    )
    context = get_dataclass_context_string(cls)

    # 5. Wrap __init__ — validates raw constructor arguments before any
    #    field is assigned onto self (matters for frozen dataclasses:
    #    nothing is ever set if validation fails)
    @functools.wraps(original_init)
    def wrapper(
        self: C,
        *args: Any,
        **kwargs: Any,
    ) -> None:

        # 5.1 Rules (cached after the first construction)
        compiled = get_compiled()

        # 5.1.1 Bind call arguments to signature — partially on purpose: a field whose
        #       default is `inspect.Parameter.empty` looks required to `inspect`, so a
        #       strict bind would reject a construction that omits it. A really missing
        #       argument is reported by the original __init__ when it is called.
        bound = signature.bind_partial(self, *args, **kwargs)
        bound.apply_defaults()

        # 5.2 Validate arguments against parameter rules — except a field the caller
        #     left out that has a default_factory: it still holds dataclasses' internal
        #     "<factory>" marker, the real value is built later inside __init__
        for name, value in bound.arguments.items():
            rule = compiled.get(name)
            if rule is None:
                continue
            if name in factory_fields and value is signature.parameters[name].default:
                continue
            validate_value(rule, value, value_name=name, context=context, exception=exception)

        # 5.3 Execute original __init__ constructor
        # noinspection PyArgumentList
        original_init(self, *args, **kwargs)

    # 6. Mark wrapper for future unwrap/double-decoration inspection — the marker points
    #    at the wrapper itself, so a copy made by a foreign functools.wraps is recognizable
    wrapper._is_validate_dataclass_wrapper = wrapper  # type: ignore[attr-defined]

    cls.__init__ = wrapper
    return cls


_DESIGN_NOTES = """
# validate_dataclass — Annotation-Driven Dataclass Field Validation

## Purpose
The dataclass counterpart to validate_call: every field is validated
against the Rule build_typing_rule builds from its annotation, on every
instance construction — reusing validate_call's own per-parameter
compiler rather than duplicating it.

---

## 1. Why This Needs No New Rule-Building Logic

A dataclass-generated __init__ has exactly one parameter per field, each
carrying that field's own type annotation — structurally the same shape
compile_parameter_rules already processes for any ordinary function.
`self` is skipped automatically, the same mechanism validate_call already
relies on for its own `self`-less functions.

---

## 2. Why This Exists at All, Given `validate_call` Already Works on `__init__`

An ordinary class's hand-written `__init__` can already be decorated
directly with `@validate_call`. `@dataclasses.dataclass` is different: it
*generates* `__init__` itself, so there is nothing to decorate at the
point the class body is written. validate_dataclass exists specifically
to run *after* that generation — decorator order (`@validate_dataclass`
above `@dataclass`) is enforced at decoration time via
`raise_not_a_dataclass_error`.

---

## 3. Validates Before Assignment, Not After (`__post_init__`)

Wrapping `__init__` itself means every field is checked against raw
constructor arguments before any of them are ever assigned onto `self`.
For a frozen dataclass, this guarantees an invalid instance is never
even partially constructed. It also transparently wraps any
user-defined `__post_init__`, since `dataclasses.dataclass` already
calls it from inside the generated `__init__` this decorator wraps.

---

## 4. No `check_return` Equivalent

A dataclass's `__init__` always returns `None` — a structural fact, not
an omitted feature.

---

## 5. `@overload` Mirrors validate_call's, for a Class Instead of a Function

`type[C]` in place of `Callable[P, R]`. No `ParamSpec` is needed here —
this decorator returns the same class object, whose own `__init__`
signature is untouched by inspection tools even though its
implementation is now wrapped.

---

## 6. Why There Is No Async Branch

Class constructors (`__init__`) are language-enforced to be purely
synchronous — instantiation syntax `obj = MyClass()` cannot be awaited.
`inspect.iscoroutinefunction(original_init)` would evaluate to `False` in
100% of cases for a dataclass-generated `__init__`, so an async wrapper
branch would be structurally unreachable dead code.

---

## 7. Double-Wrapping Guard (`_is_validate_dataclass_wrapper`) — Added for
Consistency With `validate_call`/`log_this`

This gap did not exist in an earlier revision of this file: applying
`@validate_dataclass` twice to the same class — directly, or by
re-running a decoration step against an already-decorated class in some
generated/derived code path — stacked two independent wrapper layers
around `__init__` with no detection at all, silently validating every
field twice per construction. `validate_call` and `log_this` both
already guard against this for functions via their own
`unwrap_validate_call`/`unwrap_log_this` helpers and
`_is_*_wrapper` markers; this decorator now follows the identical
pattern for classes: `wrapper` is marked with
`_is_validate_dataclass_wrapper` (a reference to the wrapper itself, see
section 12), and before compiling new rules, any existing wrapper layer of
this decorator is peeled off via its `__wrapped__` chain (the same safe,
`break`-terminated pattern used by `unwrap_validate_call`/`unwrap_log_this` —
see their own design notes for why the non-terminating nested-`getattr` version was
incorrect).

Kept inline here rather than factored into a standalone
`unwrap_validate_dataclass` helper file, since this decorator's
`_helpers/` package does not otherwise exist yet and a four-line loop
does not yet justify introducing one — revisit if a second caller ever
needs the same unwrap logic independently of this decorator.

No bypass-parameter mechanism (`_validate_call`-equivalent) has been
added alongside this guard — dataclass construction has no established
per-call reason to skip validation the way a repeatedly-invoked function
does (see `create_act.py`'s own design notes for why that mechanism
exists where it does). Add one later if a concrete need appears; nothing
here forecloses it.

---

## 8. String Annotations and Forward References

With `from __future__ import annotations` every field annotation is a string,
and a field may refer to the class itself (`parent: Node | None`) or to a class
defined further down — names that do not exist yet when this decorator runs.
Rules are therefore built through validate_call's lazy_signature_state: at
decoration time when every annotation resolves, otherwise on the first
construction (cached afterwards). See validate_call's design notes, section 11.

---

## 9. Binding Is Partial

The constructor arguments are bound with `signature.bind_partial`, exactly as in
validate_call (see its design notes, section 4). A field whose default is
`inspect.Parameter.empty` looks like a required one to `inspect`, so a strict
`bind` rejected every construction that omitted it before `__init__` could run.
Now such a field is simply absent from `bound.arguments` and is not validated; a
value that was passed is validated as usual. Too many arguments and an unknown
keyword still raise `TypeError` from the bind; a field that is really missing is
reported by the original `__init__` (Python's own message).

---

## 10. `field(default_factory=...)` — Omitted Means "Not Yet a Value"

The generated `__init__` gives a factory field the default `<factory>` (an internal
marker of `dataclasses`) and builds the real value only inside its own body, *after*
this wrapper has validated. Binding with `apply_defaults()` therefore handed the marker
to the rule, which rejected it: `C(1)` failed for a perfectly correct class.

The wrapper now skips a field when two things hold: it was declared with a factory
(find_factory_defaults) and its bound value *is* the parameter's default object — i.e.
the caller left it out. An explicit value, even one equal to what the factory would
build, is validated normally. The value the factory then produces is not validated
(it is the class's own code, not caller input).

---

## 11. `InitVar[T]` Fields

A field annotated `InitVar[T]` is an `__init__` parameter that is never stored.
`resolve_parameter_annotation` unwraps it to `T`, so it is validated like any other
argument — see its design notes, section 4.

---

## 12. The Decorator Validates Its Own Arguments

`check` and `overrides` go through verify_decorator_options, the same check
validate_call uses (see its design notes, section 12): a wrong shape, a name that is not a
field (a typo used to disable the check silently), or an override for a field `check`
leaves out raises ParamError at decoration time. The dataclass's "parameters" are the
fields of the generated `__init__`.

The wrapper marker is `wrapper._is_validate_dataclass_wrapper = wrapper` rather than
`True`: `functools.wraps` copies `__dict__`, so a foreign decorator on `__init__` would
carry a copied `True` and be peeled off as if it were ours. A copied reference points at
the inner wrapper and so differs from the layer it sits on (see unwrap_validate_call,
section 4). A hand-set `True` is still accepted.

---

## Marking Errors With `exception=`

The same option as in `validate_call`, with the same check and the same `validate_value`.
`__init__` and `__post_init__` run outside of it, so their own exceptions are never changed.
"""
