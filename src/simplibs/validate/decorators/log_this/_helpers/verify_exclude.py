import inspect
from typing import Any, Callable
# Outers
from .._validations import raise_invalid_exclude, raise_unknown_exclude_names

# Collections `exclude` may be. A str is deliberately absent: `name in "password"` is a
# substring test, not a membership test.
_NAME_COLLECTIONS = (tuple, list, set, frozenset)


def verify_exclude(
    func: Callable[..., Any],
    signature: inspect.Signature,
    exclude: Any,
) -> frozenset[str]:
    """Check `log_this`'s `exclude` and return it as a set of names.

    Args:
        func: The decorated function — used for the error card.
        signature: Its `inspect.Signature`.
        exclude: The caller's `exclude` option, as given.

    Returns:
        The names to mask, as a frozenset (fast `in` test at every call).

    Raises:
        ParamError: If `exclude` is not a collection of strings, or — for a function
            that has no `**kwargs` — it names something that is not a parameter.
    """

    # 1. A collection of strings — never a bare string
    if not (isinstance(exclude, _NAME_COLLECTIONS) and all(isinstance(name, str) for name in exclude)):
        raise_invalid_exclude(exclude)

    # 2. A function with **kwargs may receive keys the signature does not list,
    #    and those keys are masked inside the dict — an unknown name is not a mistake
    parameters = signature.parameters
    if any(param.kind is inspect.Parameter.VAR_KEYWORD for param in parameters.values()):
        return frozenset(exclude)

    # 3. Otherwise every name must be a parameter — a typo would mask nothing
    unknown = [name for name in exclude if name not in parameters]
    if unknown:
        raise_unknown_exclude_names(func, unknown, tuple(parameters))

    return frozenset(exclude)


_DESIGN_NOTES = """
# verify_exclude — Input Check of log_this's `exclude`

## Purpose
`exclude` is the one option whose mistakes leak data: a misspelled name masked nothing
and said nothing, and a plain string was matched as a substring. Checked when `log_this`
is applied, so the mistake shows up at import.

## 1. Returns a frozenset
The check already iterates the names, and every logged call tests each argument name
against them, so the normalized set is handed back and used from then on. A string can
never get that far.

## 2. Why `**kwargs` Relaxes the Name Check
`def login(**credentials)` is called as `login(password=...)`; `password` is not in
the signature but is exactly what `exclude=("password",)` should mask — inside the dict
(see format_bound_arguments). For such a function a name cannot be proven wrong, so it is
accepted. The cost is that a typo is not caught *there*; the shape check still is.

## 3. What It Does Not Check
Names of positional-only parameters are fine (they are parameters). `*args` cannot be
masked per item; its name can be excluded as a whole.
"""
