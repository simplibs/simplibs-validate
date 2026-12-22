import inspect
from types import MethodType
from typing import Any, Callable


def _is_own_layer(layer: Any) -> bool:
    """True if this very layer was created by log_this, not copied from one.

    log_this marks its wrapper with a reference to the wrapper itself. A foreign
    decorator that uses `functools.wraps` copies that attribute onto its own wrapper,
    where it then points at a *different* object. A hand-set `True` counts as own.
    """
    marker = getattr(layer, "_is_log_this_wrapper", False)
    return marker is True or marker is layer


def unwrap_log_this(
    func: Callable[..., Any]
) -> Callable[..., Any]:
    """Recursively strip existing @log_this wrapper layers from a callable.

    Unwraps functions decorated with @log_this until a non-log_this layer
    (or the underlying raw function) is reached. Preserves non-log_this
    decorators (such as @cache, @retry, or custom decorators) that are not a
    @log_this layer — also those that copied the marker through
    `functools.wraps`.

    A bound method stays bound: the layers are stripped from its `__func__` and the
    result is bound to the same `__self__` again.

    Args:
        func: The target function or callable object to unwrap.

    Returns:
        The underlying function with any @log_this wrappers removed, or `func`
        itself (the same object) when there was nothing to remove.
    """

    # 1. Initialize iteration pointer with the provided function
    current = func

    # 2. Traverse wrapper layers while the current function is a wrapper made by @log_this
    #    (a bound method only forwards the marker of its function, see step 3)
    while not inspect.ismethod(current) and _is_own_layer(current):

        # 2.1 Extract underlying wrapped callable via __wrapped__ attribute
        wrapped = getattr(current, "__wrapped__", None)

        # 2.2 Break traversal if __wrapped__ reference is missing or broken
        if wrapped is None:
            break

        # 2.3 Move to the next inner function layer
        current = wrapped

    # 3. A bound method is unwrapped through its function and bound again. A new method
    #    object is created only when something was really stripped
    if inspect.ismethod(current):
        inner = unwrap_log_this(current.__func__)
        if inner is not current.__func__:
            current = MethodType(inner, current.__self__)

    # 4. Return the clean callable stripped of all @log_this wrappers
    return current


_DESIGN_NOTES = """
# unwrap_log_this — Selective Log This Wrapper Stripper

## Purpose
Enables `@log_this` to detect and strip prior `@log_this` decoration layers
before inspecting signatures or compiling logging context.

---

## 1. Targeted Unwrapping via Explicit Marker

Unlike `inspect.unwrap`, which indiscriminately strips all `__wrapped__`
attributes until it reaches the raw function (removing useful decorators like
`@cache` or custom wrappers in the process), `unwrap_log_this` specifically
looks for its own `_is_log_this_wrapper` marker.

---

## 2. Prevention of Redundant Logging

When multiple `@log_this` decorators are accidentally stacked or reapplied
dynamically, peeling off prior layers prevents duplicate log records and
overlapping execution timers for a single function invocation.

---

## 3. The Marker Points at Its Own Wrapper (`_is_own_layer`)

The marker used to be `True`. `functools.wraps` copies the wrapped function's
`__dict__`, so a foreign decorator written with `wraps` inherited the marker too and
was peeled off together with the real `@log_this` layers:

    log_this(my_deco(already_logged_func))   # my_deco silently vanished

Now log_this sets `wrapper._is_log_this_wrapper = wrapper`. A copy on a foreign wrapper
still points at the *inner* log_this wrapper, so "marker is this layer" is false there
and the traversal stops. A marker that is literally `True` (hand-set) still counts as
own. The same rule is used by unwrap_validate_call and validate_dataclass.

---

## 4. A Bound Method Stays Bound

A bound method forwards the marker and `__wrapped__` of its function, so it is never
treated as a layer itself. Its `__func__` is unwrapped and bound to the same `__self__`
again, which keeps `self` (or `cls` of a `classmethod`). Before this,
`log_this(obj.logged_method)` removed nothing and logged every call twice. When nothing
was stripped the original object is returned (see unwrap_validate_call, section 5).
"""