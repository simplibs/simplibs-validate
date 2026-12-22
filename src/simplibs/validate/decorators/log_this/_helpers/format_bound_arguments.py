from collections.abc import Collection
from inspect import BoundArguments, Parameter
from typing import Any, Callable


class _Masked:
    """Stands in for a masked value inside a copied `**kwargs` dict; its repr is `***`."""

    __slots__ = ()

    def __repr__(self) -> str:
        return "***"


_MASKED = _Masked()


def format_bound_arguments(
    bound: BoundArguments,
    *,
    exclude: Collection[str],
    repr_func: Callable[[Any], str] = repr,
) -> str:
    """Format bound call arguments as a readable, maskable "key=value, ..." string.

    Args:
        bound: The function call's bound arguments (defaults already applied).
        exclude: Names whose value is replaced with a "***" mask instead of
            its repr — for secrets that must never reach a log. A name matches
            a parameter, and also a key inside the dict a `**kwargs` parameter
            collected.
        repr_func: Turns a value into its logged text. Defaults to plain
            `repr`; log_this passes a bounded one so huge arguments stay short.

    Returns:
        A single string like "name='chris', age=30, password=***", in
        declaration order, suitable for embedding directly into a log
        message.
    """
    parameters = bound.signature.parameters
    parts: list[str] = []

    for name, value in bound.arguments.items():

        # 1. A masked parameter — its value is never rendered at all
        if name in exclude:
            parts.append(f"{name}=***")
            continue

        # 2. The dict collected by **kwargs — mask excluded keys inside a copy
        if (
            parameters[name].kind is Parameter.VAR_KEYWORD
            and any(key in exclude for key in value)
        ):
            value = {key: _MASKED if key in exclude else item for key, item in value.items()}

        # 3. One "name=repr" fragment per bound parameter
        parts.append(f"{name}={repr_func(value)}")

    # 4. Join into the final call-signature-shaped string
    return ", ".join(parts)


_DESIGN_NOTES = """
# format_bound_arguments — log_this's Call-Signature Formatter

## Purpose
Turns an inspect.BoundArguments (already carrying applied defaults) into
a single readable string suitable for embedding in a log message —
log_this's equivalent of "what did this call look like".

---

## 1. Masking Happens Here, Not as a Filter Bolted Onto logging Itself

`exclude` is checked per-parameter-name during formatting, replacing the
value with a fixed `***` before it ever becomes part of a string. This
guarantees a masked parameter's actual value never touches any log
handler, anywhere, rather than relying on a downstream logging filter to
scrub it after the fact. A masked value is never passed to `repr_func`
at all — so it is not even rendered, let alone logged.

---

## 1a. Masking Reaches Into `**kwargs`

`def login(**credentials)` called as `login(password="x")` binds ONE parameter,
`credentials`, holding `{"password": "x"}`. Matching only the parameter name hid nothing
and the secret was logged in plain text. For a `**kwargs` parameter the keys of its dict
are therefore matched against `exclude` too, and a masked key shows as
`credentials={'password': ***}`.

The dict is copied before it is changed — the caller's own dict is never touched — and a
masked value is replaced by a tiny object whose repr is `***`, so the real value never
reaches `repr_func`. Only the top level is masked; a secret nested deeper in a value
(`{"auth": {"password": ...}}`) is not found by name and needs `log_result=False` or a
masked parameter instead.

---

## 2. `repr_func` Defaults to `repr`

`repr` (not `str`) is the debug-oriented convention. log_this injects a
bounded variant (see build_repr_func) so one huge argument cannot produce a
huge log line; calling this function without it keeps the old behavior.

---

## 3. *args / **kwargs Show Up As Themselves — With One Exception

BoundArguments already collects a function's `*args`/`**kwargs`
parameters into a tuple/dict under their own parameter name, and they
format through the same `{name}={repr_func(value)}` path as any other
parameter. The one special case is masking: the keys of a `**kwargs` dict are
matched against `exclude` (see 1a). `*args` has no names, so only the
parameter as a whole can be excluded.
"""
