import functools
import inspect
from typing import (
    Any,
    Callable,
    ParamSpec,
    TypeVar,
    overload,
)
from simplibs.rules import Rule
# Inners
from ._validations import raise_no_iterable_parameter, raise_not_callable
from ._helpers import (
    compile_parameter_rules,
    compile_return_rule,
    find_iterable_parameters,
    get_context_string,
    is_bypass_parameter,
    lazy_signature_state,
    materialize_iterator_arguments,
    should_validate,
    unwrap_validate_call,
    validate_value,
    verify_decorator_options,
    verify_exception_option,
    verify_flag_options,
)
# Annotations
P = ParamSpec("P")
R = TypeVar("R")


# ============================================================================
# Typing overloads — resolved at type-check time only, never executed.
# See validate_call's own design notes, section 6, for why these exist.
# ============================================================================

@overload
def validate_call(func: Callable[P, R]) -> Callable[P, R]: ...


@overload
def validate_call(
    func: None = None,
    *,
    check: tuple[str, ...] | None = None,
    overrides: dict[str, Rule | Callable[[Any], bool]] | None = None,
    check_return: bool = False,
    materialize_iterators: bool = False,
    exception: type[Exception] | tuple[type[Exception], ...] | None = None,
) -> Callable[[Callable[P, R]], Callable[P, R]]: ...


# ============================================================================
# Actual implementation
# ============================================================================

def validate_call(
    func: Callable[P, R] | None = None,
    *,
    check: tuple[str, ...] | None = None,
    overrides: dict[str, Rule | Callable[[Any], bool]] | None = None,
    check_return: bool = False,
    materialize_iterators: bool = False,
    exception: type[Exception] | tuple[type[Exception], ...] | None = None,
) -> Callable[P, R] | Callable[[Callable[P, R]], Callable[P, R]]:
    """Validate a function's arguments (and optionally its return value)
    against its own annotations at call time.

    Every annotated parameter is validated against the Rule that
    IsTyping/build_typing_rule would build for it — a plain type, a
    typing generic (list[int], int | None, ...), an Annotated[...]
    wrapping Rule metadata, or a Rule instance used directly as the
    annotation. Unannotated parameters are skipped unless named in
    `overrides`.

    If the function declares a reserved "_validate_call" parameter (bool or
    unannotated — see is_bypass_parameter), its value at call time
    controls whether validation runs at all for that call: True (or the
    parameter's default) validates normally, False skips every check for
    both parameters and the return value. Functions without such a
    parameter always validate — this is purely opt-in per function.

    Works identically on `async def` functions: parameters are validated
    synchronously before the call, exactly as for a sync function, and
    the return value is validated only after being awaited — never a
    bare, unresolved coroutine object.

    Args:
        func: The function to wrap. Omit when using `@validate_call(...)`
            with keyword arguments; present when used as bare `@validate_call`.
        check: If given — a tuple (or list) of parameter names — only these
            parameters are validated; every other annotated parameter is left
            unchecked. Every name listed here must be a parameter of the function
            and must have either an annotation or an entry in `overrides`
            (checked at decoration time — see ParamError below).
        overrides: Extra Rule/callable predicates per parameter name (a dict),
            combined via AllOf with whatever the parameter's own
            annotation already produces (or used alone, if the parameter
            has no annotation at all). Every key must be a parameter of the
            function, and, when `check` is given, listed in it.
        check_return: If True, the return value is also validated against
            the function's `-> ...` annotation. Raises at decoration time
            if True but no return annotation exists. Must be a real bool.
        materialize_iterators: If True, a one-shot iterator (generator,
            map, file, ...) passed to a parameter annotated as `Iterable[T]`
            is consumed once and replaced by a tuple, instead of being
            rejected — the function receives that tuple. Off by default, so
            iterators stay rejected unless this is chosen consciously.
            Parameters annotated as bare `Iterable`, and nested ones such
            as `list[Iterable[int]]`, are not affected. Must be a real bool.

        exception: An exception class, or a tuple of them, that every failed
            validation of an argument or of the return value can also be caught
            as, typically the marker class of your library. The error keeps its
            own class and builtin. Errors of the decorator's configuration and
            errors raised by the function itself are not changed.

    Returns:
        The wrapped function, validating on every call.

    Raises:
        ParamError: At decoration time, if the decorated object is not callable,
            if `check_return` / `materialize_iterators` is not a bool, if `exception`
            is not an exception class or a tuple of them, if `check`
            is not a collection of names or `overrides` is not a dict of
            name -> Rule/callable, if either names something that is not a
            parameter of the function, if an override belongs to a parameter
            that `check` leaves out, if `check` names a parameter that
            has neither an annotation nor an `overrides` entry, or if
            `check_return=True` is given but the function has no return
            annotation, or if `materialize_iterators=True` is given but no
            validated parameter is annotated as `Iterable[T]`, or if an
            annotation cannot be resolved. When an annotation refers to a name
            that does not exist yet at decoration time (a class defined further
            down the module, a method annotated with its own class), the last
            three checks happen on the first call instead.
    """

    # 1. Reject on/off options that are not a real bool (a text would count as True)
    verify_flag_options(
        "validate_call",
        check_return=check_return,
        materialize_iterators=materialize_iterators,
    )

    verify_exception_option("validate_call", exception)

    # 2. Support both @validate_call and @validate_call(...) syntax forms
    if func is None:
        return lambda f: validate_call(
            f,
            check=check,
            overrides=overrides,
            check_return=check_return,
            materialize_iterators=materialize_iterators,
            exception=exception,
        )

    # 3. Only a callable can be wrapped
    if not callable(func):
        raise_not_callable(func)

    # 4. Peel off existing @validate_call wrappers to prevent double validation
    raw_func = unwrap_validate_call(func)

    # 5. Binding needs only parameter names, which are always available
    signature = inspect.signature(raw_func)
    context = get_context_string(raw_func)
    has_bypass = any(is_bypass_parameter(p) for p in signature.parameters.values())

    # 6. `check` / `overrides` must be well-formed and name real parameters — otherwise
    #    a typo would make the decorator silently validate nothing
    verify_decorator_options("validate_call", raw_func, signature, check=check, overrides=overrides)

    # 6.1 Snapshot the collections: the rules may be built later (section 11), and the
    #     remembered settings must be the ones that are really applied
    check = None if check is None else tuple(check)
    overrides = None if overrides is None else dict(overrides)
    settings = {
        "check": check,
        "overrides": overrides,
        "check_return": check_return,
        "materialize_iterators": materialize_iterators,
        "exception": exception,
    }

    # 7. Rules need real annotation objects. They are built once — at decoration
    #    time when every annotation can be resolved, otherwise on the first call
    #    (a name used in an annotation may not exist yet while the module loads)
    def build_state(resolved: inspect.Signature) -> tuple[dict[str, Rule], Rule | None, tuple[str, ...]]:
        compiled = compile_parameter_rules(raw_func, resolved, check=check, overrides=overrides or {})
        return_rule = compile_return_rule(raw_func, resolved, check_return=check_return)
        iterable_names = (
            find_iterable_parameters(resolved, frozenset(compiled)) if materialize_iterators else ()
        )
        if materialize_iterators and not iterable_names:
            raise_no_iterable_parameter(raw_func)
        return compiled, return_rule, iterable_names

    get_state = lazy_signature_state(raw_func, build_state)

    # 8. Async functions need an async wrapper so the return-value rule
    #    validates the awaited result, not a bare coroutine object
    if inspect.iscoroutinefunction(raw_func):

        @functools.wraps(raw_func)
        async def async_wrapper(
            *args: P.args,
            **kwargs: P.kwargs,
        ) -> R:

            # 8.1 Rules (cached after the first call)
            compiled, return_rule, iterable_names = get_state()

            # 8.2 Bind call arguments to signature — partially on purpose: a parameter
            #     whose default is `inspect.Parameter.empty` looks required to `inspect`,
            #     so a strict bind would reject a call that omits it. A really missing
            #     argument is reported by the function itself when it is called.
            bound = signature.bind_partial(*args, **kwargs)
            bound.apply_defaults()
            validate = should_validate(bound, has_bypass=has_bypass)

            # 8.3 Replace one-shot iterators (opt-in) before they are validated
            if validate and materialize_iterator_arguments(bound, iterable_names):
                args, kwargs = bound.args, bound.kwargs

            # 8.3.1 Validate arguments against parameter rules
            if validate:
                for name, value in bound.arguments.items():
                    rule = compiled.get(name)
                    if rule is not None:
                        validate_value(rule, value, value_name=name, context=context, exception=exception)

            # 8.4 Execute target async function
            result = await raw_func(*args, **kwargs)

            # 8.5 Validate return value if requested
            if validate and return_rule is not None:
                validate_value(
                    return_rule, result, value_name="return value", context=context, exception=exception
                )

            # 8.6 Return validated result
            return result

        # 8.7 Mark wrapper for future unwrap inspection — the marker points at the
        #     wrapper itself, so a copy made by a foreign `functools.wraps` is recognizable
        async_wrapper._is_validate_call_wrapper = async_wrapper  # type: ignore[attr-defined]
        async_wrapper._validate_call_settings = settings  # type: ignore[attr-defined]
        return async_wrapper

    # 9. Plain synchronous wrapper
    @functools.wraps(raw_func)
    def sync_wrapper(
        *args: P.args,
        **kwargs: P.kwargs,
    ) -> R:

        # 9.1 Rules (cached after the first call)
        compiled, return_rule, iterable_names = get_state()

        # 9.2 Bind call arguments to signature — partially on purpose: a parameter
        #     whose default is `inspect.Parameter.empty` looks required to `inspect`,
        #     so a strict bind would reject a call that omits it. A really missing
        #     argument is reported by the function itself when it is called.
        bound = signature.bind_partial(*args, **kwargs)
        bound.apply_defaults()
        validate = should_validate(bound, has_bypass=has_bypass)

        # 9.3 Replace one-shot iterators (opt-in) before they are validated
        if validate and materialize_iterator_arguments(bound, iterable_names):
            args, kwargs = bound.args, bound.kwargs

        # 9.3.1 Validate arguments against parameter rules
        if validate:
            for name, value in bound.arguments.items():
                rule = compiled.get(name)
                if rule is not None:
                    validate_value(rule, value, value_name=name, context=context, exception=exception)

        # 9.4 Execute target function
        result = raw_func(*args, **kwargs)

        # 9.5 Validate return value if requested
        if validate and return_rule is not None:
            validate_value(
                return_rule, result, value_name="return value", context=context, exception=exception
            )

        # 9.6 Return validated result
        return result

    # 9.7 Mark wrapper for future unwrap inspection (see 8.7)
    sync_wrapper._is_validate_call_wrapper = sync_wrapper  # type: ignore[attr-defined]
    sync_wrapper._validate_call_settings = settings  # type: ignore[attr-defined]
    return sync_wrapper


_DESIGN_NOTES = """
# validate_call — Annotation-Driven Argument Validation Decorator

## Purpose
Applies IsTyping's decomposition to an entire function signature at once:
every annotated parameter (and optionally the return value) is validated
on every call, using exactly the same Rule-building machinery IsTyping
already provides — no parallel logic for interpreting annotations exists
here.

---

## 1. Why This Needs No Case-1/2/3 Branching of Its Own

A parameter's annotation can be a bare Rule instance, an Annotated[...]
wrapping Rule metadata, or an ordinary typing construct — all three are
handled identically by build_typing_rule itself. This decorator never
needs to ask "what kind of annotation is this" — that question belongs
entirely to IsTyping's decomposition layer, not to this one.

---

## 2. All Compilation Logic Lives in Dedicated Helpers

`compile_parameter_rules` (per-parameter: annotation + override + `check`
filtering) and `compile_return_rule` (the single return-value rule +
`check_return` guard) hold every real decision this decorator makes about
*what* to validate. This file itself contains none of that logic — only
the `@validate_call`/`@validate_call(...)` dispatch and the wrapper
closure that calls into both.

---

## 3. Unwrapping and Compilation Happen Once, at Decoration Time

`validate_call` invokes `unwrap_validate_call` prior to inspection to ensure
no redundant `@validate_call` layers are stacked. Every helper
(`compile_parameter_rules`, `compile_return_rule`, and the `has_bypass` check)
runs exactly once, when `@validate_call` is applied to a function — never per
call.

---

## 4. `bound.apply_defaults()` — Defaults Are Validated Too

Without this, a parameter left at its default value would never appear
in `bound.arguments` and would silently skip validation — including
cases where the default itself violates the parameter's own annotation.

The binding itself is partial (`bind_partial`), not strict. `inspect` cannot tell a
default of `inspect.Parameter.empty` (or `inspect.Signature.empty` — the same object)
from "no default", so a strict `bind` rejected every call that omitted such a
parameter before the function could run, even with `_validate_call=False` (the bind
runs before the bypass is read). With a partial bind such a parameter is simply
absent from `bound.arguments` and is not validated; one that was passed is validated
as usual. What a strict bind used to report is still reported: too many arguments,
an unknown keyword and a duplicated argument raise `TypeError` from the bind itself;
an argument that is really missing raises `TypeError` from the function call
(Python's own message), because `validate_call` cannot know whether a parameter
without a visible default is required.

---

## 5. Return-Value Validation Is Opt-In, and Symmetric With `check`'s Guard

`check_return` defaults to False. When explicitly requested but no return
annotation exists, `compile_return_rule` raises at decoration time.

---

## 6. `@overload` for Full Signature-Preserving Type Hints

Two `@overload` signatures precede the real implementation — see
`is_bypass_parameter`/`should_validate`'s own docs for the bypass
mechanism and `create_action`'s own design notes for how it composes
with dynamically-generated functions.

---

## 7. Async Functions Get Their Own Wrapper Branch

Parameter validation itself never needs to be async — every argument is
known before the call starts. What differs for a coroutine function is
only how its **result** is obtained (must be awaited before the return
rule can validate it, not a bare coroutine object).

---

## 8. The Reserved Bypass Switch (`_validate_call`) — No Kwargs Stripping Needed

`is_bypass_parameter` only ever reports `has_bypass=True` for a function
that *itself declares* a parameter literally named `_validate_call` in
its own signature — that is exactly how `has_bypass` is computed
(`any(is_bypass_parameter(p) for p in signature.parameters.values())`).
This means whenever `_validate_call` is a valid keyword for a given call,
it is *already* one of `raw_func`'s own real parameters — `raw_func(*args,
**kwargs)` calling with it present is correct, expected behavior, not
something that needs to be filtered out first.

An earlier revision of this wrapper contained a `clean_kwargs` block that
attempted to strip `_validate_call` from `kwargs` before calling
`raw_func` whenever `_validate_call not in signature.parameters` — but
that condition can never be true when `has_bypass` is also true, since
`has_bypass` itself is only ever set by finding `_validate_call` inside
`signature.parameters` in the first place. The block was unreachable
dead code and has been removed. (It was also unreachable for the
opposite reason on functions with `has_bypass=False`: `signature.bind_partial()`
just above it already raises `TypeError` for an unexpected
`_validate_call` keyword before that code could ever run.)

Per this decorator's own documented contract, `_validate_call` — when a
function declares it — is "passed through to the function body unchanged,
so the function can inspect or forward it if it wants to." A function
that wants to silently swallow the flag rather than act on it (as
`create_action`'s generated `act` does, deliberately never forwarding it
into the wrapped business function — see `create_act.py`'s own design
notes) is responsible for doing that itself, inside its own body. That
decision belongs to the function being decorated, not to this decorator.

---

## 9. Selective Wrapper Marker (`_is_validate_call_wrapper`)

Both returned wrappers attach `_is_validate_call_wrapper`, set to **the wrapper
itself**. This explicit marker enables `unwrap_validate_call` to surgically
identify and peel away prior `@validate_call` layers without stripping away
arbitrary user decorators (such as `@cache` or `@retry`).

Why a reference and not `True`: `functools.wraps` copies the wrapped function's
`__dict__`, so a user decorator written with `wraps` would carry a copied `True`
and be mistaken for a validate_call layer. A copied reference still points at the
*inner* wrapper, so "marker is this layer" separates a real layer from a copy
(see unwrap_validate_call, section 4).

---

## 10. `materialize_iterators` — Opt-In Conversion Instead of Rejection

`Iterable[T]` rejects one-shot iterators (IsReiterable), because validating
one would silently exhaust it before the function ever runs. Rejection stays
the default. `materialize_iterators=True` lets the caller of the decorator
choose, consciously, to consume the iterator once and hand the function a
tuple instead — so nothing is changed silently.

* **Scope:** only validated parameters annotated `Iterable[T]` (also inside
  a union or `Annotated`). Bare `Iterable` is never rejected and so is never
  converted — a function that wants the lazy iterator keeps it. Detected once
  at decoration time (find_iterable_parameters).
* **Call time:** materialize_iterator_arguments replaces Iterator arguments
  in `bound.arguments`. Only when something was converted does the wrapper
  call the function with `bound.args` / `bound.kwargs`; otherwise the original
  `args` / `kwargs` are used unchanged.
* **Bypass:** with `_validate_call=False` nothing is converted — a bypassed
  call is passed through exactly as given.
* **Decoration-time guard:** the flag with no eligible parameter raises
  ParamError (raise_no_iterable_parameter) rather than silently doing nothing.
* **Caveat:** infinite or huge iterators are the user's responsibility once
  the flag is on.
* **Known limit:** the call is rebuilt from `bound.args` / `bound.kwargs`. A
  parameter that was omitted because its default is `inspect.Parameter.empty`
  leaves a gap, and a positional-only parameter *after* such a gap would be passed
  by keyword and fail. Parameters that can also be given by keyword (the usual
  case) are unaffected.

---

## 11. String Annotations and Forward References

Annotations written as strings — by hand, or all of them at once by
`from __future__ import annotations` — are turned into real objects before any
rule is built (resolve_signature), so build_typing_rule, the `Iterable[T]`
detection and the return-value rule always see actual types. Annotations that
are already objects are never touched, so existing code behaves as before.

* **Binding is separate from resolving.** `signature.bind_partial(...)` needs only
  parameter names, so the wrapper binds with the plain signature and never
  depends on resolution.
* **Early when possible, late when needed.** If every name exists while the
  decorator runs, the rules are built immediately and configuration errors are
  raised at decoration time as always. If a name does not exist yet — a method
  annotated with its own class, a class defined further down the module — the
  rules are built on the first call and cached (lazy_signature_state); the
  configuration errors of that one function are then raised on that first call.
* **Still missing at the first call** is reported by
  raise_unresolvable_annotation (a class defined inside another function, a name
  imported only under TYPE_CHECKING, a typo).

---

## 12. The Decorator Validates Its Own Arguments

A validation library that silently accepts wrong options defeats its own purpose, so
every option is checked when the decorator is applied (verify_flag_options,
verify_decorator_options; both raise ParamError):

* **Flags** (`check_return`, `materialize_iterators`) must be real bools. `"no"` is
  truthy and used to switch the option ON. Checked first, even before `func` is known,
  so `@validate_call(check_return="yes")` fails on its own line.
* **`func`** must be callable (`validate_call(42)` used to end in a bare `TypeError`
  from `inspect.signature`).
* **`check`** must be a tuple / list / set / frozenset of strings. A plain string is
  rejected: the filter is `name in check`, which on a string is a substring test.
* **`overrides`** must be a dict of `str -> Rule | callable`.
* **Names** in `check` and `overrides` must be parameters of the function. A typo used
  to disable the check without a word. The error suggests the closest real name.
* **An override for a parameter `check` leaves out** is an error — it could never run.

The price: one `overrides` dict can no longer be shared by functions that do not all have
its names; `override_rules(...)` per function is the way. Everything is checked before a
single rule is built, from the plain signature, so none of it depends on annotation
resolution (section 11).

---

## The Settings Stay Readable
Each wrapper carries `_validate_call_settings`, the options it was built with. Code that
removes the layer and builds its own reads them first through `get_call_decorator_settings`,
so `check`, `overrides` and the rest are not lost. `check` and `overrides` are copied when
the decorator is applied; changing the passed collections later has no effect.

---

## Marking Errors With `exception=`

A library that validates its inputs with this decorator can make its own marker class catch
those failures. The value is checked when the decorator is applied and used by `validate_value`
for arguments and for the return value. The function itself runs outside of that, so its own
exceptions are never changed. Applying `validate_call` again replaces the settings, including
`exception`, as with every other option.
"""
