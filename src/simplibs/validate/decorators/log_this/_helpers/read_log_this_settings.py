import inspect
from typing import Any, Callable

# Inners
from .unwrap_log_this import _is_own_layer


def read_log_this_settings(
    func: Callable[..., Any]
) -> dict[str, Any] | None:
    """Return the options of the @log_this layer that is outermost on a callable.

    Args:
        func: A function or method, decorated or not.

    Returns:
        A new dict of the keyword options of the decorator, or None if the
        outermost layer of `func` was not created by @log_this.
    """

    # 1. A bound method carries the layer on its function
    layer = func.__func__ if inspect.ismethod(func) else func

    # 2. Only a layer of our own counts, not a copy made by `functools.wraps`
    settings = getattr(layer, "_log_this_settings", None) if _is_own_layer(layer) else None
    if settings is None:
        return None
    result = dict(settings)

    return result


_DESIGN_NOTES = """
# read_log_this_settings — Options of One Layer

## Purpose
The reading counterpart of `unwrap_log_this`: it looks at the same layer the unwrap
helper would remove, and uses the same ownership test, so that a marker or settings
copied by a foreign `functools.wraps` are never read.
"""
