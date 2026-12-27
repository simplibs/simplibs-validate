import inspect
from typing import Any, Callable

# Inners
from .unwrap_validate_call import _is_own_layer


def read_validate_call_settings(
    func: Callable[..., Any]
) -> dict[str, Any] | None:
    """Return the options of the @validate_call layer that is outermost on a callable.

    Args:
        func: A function or method, decorated or not.

    Returns:
        A new dict of the keyword options of the decorator, or None if the
        outermost layer of `func` was not created by @validate_call.
    """

    # 1. A bound method carries the layer on its function
    layer = func.__func__ if inspect.ismethod(func) else func

    # 2. Only a layer of our own counts, not a copy made by `functools.wraps`
    settings = getattr(layer, "_validate_call_settings", None) if _is_own_layer(layer) else None
    if settings is None:
        return None
    result = dict(settings)

    # 3. The dict of overrides is copied too, so the caller cannot change the layer
    if result["overrides"] is not None:
        result["overrides"] = dict(result["overrides"])

    return result


_DESIGN_NOTES = """
# read_validate_call_settings — Options of One Layer

## Purpose
The reading counterpart of `unwrap_validate_call`: it looks at the same layer the unwrap
helper would remove, and uses the same ownership test, so that a marker or settings
copied by a foreign `functools.wraps` are never read.
"""
