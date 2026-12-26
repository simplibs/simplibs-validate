class SimplibsValidateError(Exception):
    """Marks every exception raised by simplibs-validate.

    It is mixed into each error card the library raises, so a caller can catch
    everything that came from this library with one `except SimplibsValidateError`,
    next to the card's own class (`ParamError`) and the builtin it wraps
    (`TypeError` / `ValueError`).
    """


_DESIGN_NOTES = """
# SimplibsValidateError — Origin Marker of simplibs-validate

## Purpose
A tag that says "this exception came from simplibs-validate". It lets a caller
tell the library's exceptions from any other and catch them in one place.

---

## 1. A Marker, Not a Card

It inherits only from `Exception` and has no body. The cards (`ParamError`)
already carry all the logic of `simplibs-exception`, and every one of them is a
`SimpleError`, so `except SimpleError` already catches the whole ecosystem.
Inheriting the card machinery here would pull `__init__`, `__new__`, `__reduce__`
and `__str__` into a class whose only job is to be a label.

---

## 2. Composed Into Every Card

Each card is raised with `exception=(SimplibsValidateError, <builtin>)`, for
example `exception=(SimplibsValidateError, TypeError)`. `simplibs-exception`
composes one class from the card, the marker and the builtin (the dependency
bound `simplibs-exception>=1.4.0` guarantees the tuple form), so one raised
object is at the same time:

* `ParamError` — the kind of problem,
* `TypeError` / `ValueError` — Python compatibility for existing `except`,
* `SimplibsValidateError` — the library it came from.

The marker is always the first element of the tuple.
`tests/test_exception_origin.py` (`assert_exception_origin` of
`simplibs.exception.testing`) reads the sources before an upload and finds a card
or a validating decorator that was written without it;
`tests/exceptions/test_SimplibsValidateError.py` checks the raised errors.

---

## 3. Which Builtin

A wrong *kind* of argument (a text where a collection of names belongs, a
non-bool flag, something that is not callable) is a `TypeError`. A right kind
with a wrong *content* (a name that is not a parameter, a conflicting option, a
missing rule) is a `ValueError`. The three cards of `tools/` keep the
`ValueError` they always had.

---

## 4. What It Does Not Mark

A value that fails a rule at run time raises a `ValidationError` — the one the
rule builds (it carries `SimplibsRulesError`) or, for a plain callable, the one
`simplibs-exception` builds — and neither carries this marker. The marker is for
the mistakes of the person who configures the library (a decorator, a tool, a
validator), not for the data that fails validation.
"""
