from typing import Any, NamedTuple


class CallDecoratorSettings(NamedTuple):
    """The options of the call decorators found on a callable.

    Attributes:
        validate_call: The keyword options of `validate_call`, or None without that layer.
        log_this: The keyword options of `log_this`, or None without that layer.
    """

    validate_call: dict[str, Any] | None
    log_this: dict[str, Any] | None


_DESIGN_NOTES = """
# CallDecoratorSettings — What get_call_decorator_settings Returns

## Purpose
Each field is either None (no such layer, which differs from a layer with default
options) or a dict that can be passed straight back: `validate_call(f, **settings.validate_call)`.
"""
