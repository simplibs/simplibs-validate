from typing import Any, Callable
# Inners
from .log_this import unwrap_log_this
from .validate_call import unwrap_validate_call


def unwrap_call_decorators(
    func: Callable[..., Any]
) -> Callable[..., Any]:
    """Strip every @validate_call and @log_this layer from a callable.

    The layers may be stacked in any order and depth. Use it before wrapping a
    function in a pipeline of your own that validates or logs, so that neither
    happens twice.

    * A foreign decorator is kept, also when it copied our markers through
      `functools.wraps`, and it is a boundary: the layers below it stay.
    * A bound method stays bound, an `async` function stays `async`.
    * The settings of a removed layer (`check`, `overrides`, `level`, `exclude`,
      `logger`, ...) are dropped with it; read them first with
      `get_call_decorator_settings` if they have to be kept.
    * `validate_dataclass` is not affected: it decorates a class, not a call.

    Args:
        func: The function or method to unwrap.

    Returns:
        The callable below our layers, or `func` itself (the same object) when
        there was nothing to remove.
    """

    # 1. Each helper removes only its own layers, so alternate them until
    #    a whole round removes nothing
    while True:
        unwrapped = unwrap_log_this(unwrap_validate_call(func))
        if unwrapped is func:
            return func
        func = unwrapped


_DESIGN_NOTES = """
# unwrap_call_decorators — Strip Our Layers From a Callable

## Purpose
The public way to remove `@validate_call` and `@log_this` from a callable. A library
built on top (such as `simplibs-actions` with `create_action`) wraps functions in its
own validation and logging, and without this it would have to import the private
helpers, whose paths may change in any version.

---

## 1. It Only Composes
The knowledge of what a layer is, and how a bound method is kept, lives in
`unwrap_validate_call` and `unwrap_log_this`. This function alternates them, because
the two kinds of layers can be interleaved. The helpers stay private.

---

## 2. The Loop Ends by Identity
Both helpers return the very object they were given when they removed nothing, also
for bound methods.

---

## 3. The Decorators Themselves Do Less
`validate_call` and `log_this` each remove only their own kind of layer, and only the
outermost ones. So `validate_call(f)`, where `f` is `@log_this` above
`@validate_call`, keeps both and validates twice. That is deliberate: removing the
other layer would mean putting it back with its original settings. Code that replaces
both kinds calls this function first.

---

## 4. Settings Are Not Carried Over
The result is the callable without the layers, so their options are gone. A caller
that has to respect them reads them first with `get_call_decorator_settings`.
"""
