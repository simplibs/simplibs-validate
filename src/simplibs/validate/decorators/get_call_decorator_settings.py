from typing import Any, Callable

# Inners
from .CallDecoratorSettings import CallDecoratorSettings
from .log_this import read_log_this_settings, unwrap_log_this
from .validate_call import read_validate_call_settings, unwrap_validate_call


def get_call_decorator_settings(
    func: Callable[..., Any]
) -> CallDecoratorSettings:
    """Read the options of the @validate_call and @log_this layers of a callable.

    The companion of `unwrap_call_decorators`: read the settings, unwrap, and
    pass them to the layers you build yourself. It looks at exactly the layers
    that the unwrapping removes.

    * With several layers of one kind, the outermost one wins.
    * A foreign decorator is a boundary: nothing below it is read.
    * The callable is not changed.

    Args:
        func: The function or method to inspect.

    Returns:
        CallDecoratorSettings with a new dict of keyword options for each
        decorator found, and None for a decorator that is not there.
    """

    validate_settings: dict[str, Any] | None = None
    log_settings: dict[str, Any] | None = None

    # 1. Walk down the layers the same way unwrap_call_decorators does,
    #    keeping the first settings found of each kind
    while True:
        if validate_settings is None:
            validate_settings = read_validate_call_settings(func)
        inner = unwrap_validate_call(func)
        if log_settings is None:
            log_settings = read_log_this_settings(inner)
        unwrapped = unwrap_log_this(inner)
        if unwrapped is func:
            return CallDecoratorSettings(validate_settings, log_settings)
        func = unwrapped


_DESIGN_NOTES = """
# get_call_decorator_settings — Keep the Settings of Removed Layers

## Purpose
A library that builds its own validation and logging around a function removes our layers
with `unwrap_call_decorators`. Without this function the user's `overrides`, `check` or
`exclude` disappeared silently: a rejected value passed and a masked secret was logged.

---

## 1. Reading Is Separate From Unwrapping
`unwrap_call_decorators` keeps its return value, so existing callers are not affected.

---

## 2. Outermost Wins
`validate_call` and `log_this` replace their own earlier layers, options included. The same
rule applies when layers of one kind are separated by a layer of the other kind.

---

## 3. What the Caller Still Has to Decide
The order of the two kinds of layers is not reported. The names in `check`, `overrides` and
`exclude` belong to the original signature, so a caller that splits the parameters among
several functions has to split the settings too.
"""
