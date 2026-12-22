import inspect
from types import MethodType
from typing import Any, Callable


def _is_own_layer(layer: Any) -> bool:
    """True if this very layer was created by validate_call, not copied from one.

    validate_call marks its wrapper with a reference to the wrapper itself. A foreign
    decorator that uses `functools.wraps` copies that attribute onto its own wrapper,
    where it then points at a *different* object — so "points at me" tells the two apart.
    A hand-set `True` (a marker written without a wrapper to point at) counts as own.
    """
    marker = getattr(layer, "_is_validate_call_wrapper", False)
    return marker is True or marker is layer


def unwrap_validate_call(
    func: Callable[..., Any]
) -> Callable[..., Any]:
    """Recursively peel off any existing @validate_call wrappers from a callable.

    Traverses the `__wrapped__`/`__func__` chain as long as the current
    layer is a wrapper created by validate_call (it carries the
    `_is_validate_call_wrapper` marker pointing at itself). Other wrappers
    (e.g., custom decorators, `@cache`, `@retry`) — including one that copied
    the marker through `functools.wraps` — are preserved intact.

    A bound method stays bound: the layers are stripped from its `__func__` and the
    result is bound to the same `__self__` again.

    Args:
        func: The decorated function or callable to unwrap.

    Returns:
        The underlying function with all `@validate_call` decorator layers removed,
        or `func` itself (the same object) when there was nothing to remove.
    """

    # 1. Initialize traversal with the input callable
    current = func

    # 2. Iterate while the current function layer is a wrapper made by @validate_call
    #    (a bound method only forwards the marker of its function, see step 3)
    while not inspect.ismethod(current) and _is_own_layer(current):

        # 2.1 Prefer __wrapped__ (the standard functools.wraps target)
        next_layer = getattr(current, "__wrapped__", None)

        # 2.2 Fall back to __func__ for layers without __wrapped__
        #     (e.g. bound/unbound method wrappers, some descriptor objects)
        if next_layer is None:
            next_layer = getattr(current, "__func__", None)

        # 2.3 Neither attribute exists — stop here rather than loop forever
        if next_layer is None:
            break

        # 2.4 Descend to the next inner layer
        current = next_layer

    # 3. A bound method is unwrapped through its function and bound again. A new method
    #    object is created only when something was really stripped
    if inspect.ismethod(current):
        inner = unwrap_validate_call(current.__func__)
        if inner is not current.__func__:
            current = MethodType(inner, current.__self__)

    # 4. Return the fully unwrapped callable without @validate_call layers
    return current


_DESIGN_NOTES = """
# unwrap_validate_call — Selective validate_call Unwrap Helper

## Purpose
Strips away previous `@validate_call` wrapper layers from a given function,
preventing duplicate validation runs and redundant type checks when a function
is decorated multiple times or passed through validation-enabled factory
pipelines (such as `create_action`).

---

## 1. Surgical Unwrapping vs. `inspect.unwrap`

Standard `inspect.unwrap` blindly strips all `__wrapped__` layers until it
reaches the innermost function. This would erroneously strip essential
user-level decorators like `@cache`, `@retry`, or custom domain decorators.
By checking the `_is_validate_call_wrapper` marker, this helper selectively
peels off *only* `@validate_call` layers, keeping all other functional
wrappers intact.

---

## 2. Decoupled and Modular Design

This helper isolates the unwrapping traversal logic away from `validate_call`'s
main body and compilation pipelines. It operates purely on python object
reflection and attribute inspection, ensuring no circular imports or side
effects occur during decoration time.

---

## 3. Fallback Sequence — Corrected to Actually Terminate

Each loop iteration resolves the next layer in three explicit, sequential
steps: try `__wrapped__` first (the standard `functools.wraps` target);
if absent, try `__func__` (for bound/unbound method wrappers or specific
descriptor objects that don't set `__wrapped__`); if *neither* is
present, `break` immediately.

An earlier version of this helper wrote that fallback as a single nested
expression — `getattr(current, "__wrapped__", getattr(current, "__func__", current))`
— falling back to `current` itself when neither attribute existed. That
is the opposite of safe: if an object ever carried
`_is_validate_call_wrapper = True` without either `__wrapped__` or
`__func__` (precisely the "custom wrapper class" case the old comment
cited as the reason for the fallback), `current = current` would leave
the loop condition unchanged and the `while` would never terminate. The
explicit `break` above is what actually delivers the "guaranteed safety"
the old comment claimed but did not provide.

---

## 4. The Marker Points at Its Own Wrapper (`_is_own_layer`)

The marker used to be `True`. `functools.wraps` copies the wrapped function's
`__dict__` onto the new wrapper, so a *foreign* decorator written with `wraps`
inherited `_is_validate_call_wrapper = True` as well, and this helper took its
wrapper for a validate_call layer and peeled it off together with the real ones:

    validate_call(my_deco(already_validated_func))   # my_deco silently vanished

Now validate_call sets `wrapper._is_validate_call_wrapper = wrapper`. The copy on a
foreign wrapper still points at the *inner* validate_call wrapper, so
`marker is layer` is false there and the traversal stops, keeping `my_deco`.

* **Hand-set `True` still works.** A marker that is literally `True` (set without a
  wrapper to point at, as in tests or hand-built layers) is accepted as own.
* **Consequence.** With a foreign decorator between two `@validate_call`, nothing is
  peeled, so the arguments are validated by both. Keeping the user's decorator is
  deliberate; validating twice is the harmless side of it.

---

## 5. A Bound Method Stays Bound

`getattr` on a bound method forwards to its function, so following `__wrapped__` from
a bound method used to end at the plain function and lose `self` (or `cls` of a
`classmethod`):

    validate_call(obj.validated_method)(1)   # TypeError: missing ... 'data'

A bound method is therefore never treated as a layer itself. Its `__func__` is
unwrapped and bound to the same `__self__` again. When nothing was stripped the
original object is returned: every `MethodType(...)` is a new object, and
`unwrap_call_decorators` recognises "nothing left to strip" by identity.
"""
