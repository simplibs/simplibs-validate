from collections.abc import Mapping, Iterable
from typing import Any
from simplibs.sentinels import UNSET, UnsetType
from simplibs.rules import (
    Rule,
    AllOf,
    is_instance as _is_instance,
    has_length as _has_length,
    has_key as _has_key,
    has_keys as _has_keys,
)
# Inners
from ._validations import raise_invalid_has_keys


def mapping_rule(
    *,
    min_length: int | None = None,
    max_length: int | None = None,
    length: int | None = None,
    has_key: Any | UnsetType = UNSET,
    has_keys: tuple[Any, ...] | None = None,
) -> Rule:
    """Compose a Rule validating a mapping against the given optional constraints.

    Any `collections.abc.Mapping` is accepted — a `dict` (and its subclasses), but also
    a read-only `MappingProxyType`, `ChainMap`, `UserDict`, `os.environ` or a custom mapping.

    Args:
        min_length: Minimum allowed number of entries. Conflicts with `length` (raises ParamError).
        max_length: Maximum allowed number of entries. Conflicts with `length` (raises ParamError).
        length: Exact required number of entries. Conflicts with
            min_length/max_length (raises ParamError).
        has_key: If given, the value must contain this single key (HasKey).
            Uses the UNSET sentinel rather than None, since None is itself
            a valid key and must remain distinguishable from "no
            constraint given".
        has_keys: If given, the value must contain all of these keys
            (HasKeys). Given as a tuple even for a single key, e.g.
            `has_keys=("id",)`.

    Returns:
        A single Rule instance — `IsInstance(Mapping)` itself if no
        constraint is given, otherwise an AllOf combining the type check
        with every given constraint.
    """
    # 1. Base type check
    parts: list[Rule] = [_is_instance(Mapping)]

    # 2. Length — passed through as-is; HasLength validates the
    #    length vs. min_length/max_length conflict itself
    if length is not None or min_length is not None or max_length is not None:
        parts.append(_has_length(length, min_length=min_length, max_length=max_length))

    # 3. Single-key membership
    if has_key is not UNSET:
        parts.append(_has_key(has_key))

    # 4. Multi-key membership
    if has_keys is not None:
        if isinstance(has_keys, (str, bytes, bytearray)) or not isinstance(has_keys, Iterable):
            raise_invalid_has_keys(has_keys)
        parts.append(_has_keys(*has_keys))

    # 5. Collapse to a single Rule
    return (
        AllOf(*parts)
        if len(parts) > 1
        else parts[0]
    )


_DESIGN_NOTES = """
# mapping_rule — Composed Mapping Validation Rule

## Purpose
Layer-3 composition specifically for mapping values — the key-membership
counterpart to `container_rule.py`, which intentionally leaves
`has_key`/`has_keys` out (see its design notes, section 3). See
`string_rule.py`'s design notes for the shared pattern this module
follows.

---

## 1. Base Check Is `IsInstance(Mapping)`, Not `IsContainer` and Not `dict`

`IsContainer` accepts any non-string collection. That is too broad a base
for a rule whose purpose is key-membership checks, which only make sense
for mapping types. `is_instance(collections.abc.Mapping)` narrows the base check
to exactly what this module's constraints assume: `len()` and `key in value`.

An earlier version used `is_instance(dict)`. The rule is called *mapping*, yet it
rejected every mapping that is not a `dict` subclass — `MappingProxyType` (the
read-only view returned by `cls.__dict__`), `ChainMap`, `UserDict`, `os.environ`
(a `MutableMapping`, not a `dict`) and any custom `Mapping`. The name and the
behavior now agree. Everything the old check accepted is still accepted
(`dict`, `OrderedDict`, `defaultdict` are all Mappings), so the change only widens.

* **What the caller gets.** The validated value is a `Mapping`, not necessarily a
  `dict`: it has no `.update()` or `.setdefault()` guarantee. Code that needs a real
  `dict` adds `is_instance(dict)` itself.
* **`str` and `bytes`** are not Mappings, so they are still rejected.

---

## 2. `has_key` Is the One Parameter That Still Needs `UNSET`

Every other parameter across the composed-rule modules defaults safely to
`None`, because `None` can never be a legitimate value for what they
constrain (a length, a prefix, a numeric threshold, ...). `has_key` is
the exception in this whole batch: a dict may legitimately use `None`
itself as a key, so `mapping_rule(has_key=None)` — "the value must
contain the key `None`" — has to remain distinguishable from "no key
constraint given at all". Hence `UNSET`/`UnsetType`, imported alongside
`None`-based parameters in the same function without contradiction — each
sentinel is used exactly where it is the only safe choice.

`has_keys` does not need this: the *tuple itself* is never a meaningful
key, even though individual keys inside it may be `None`.

---

## 3. `has_key` and `has_keys` Can Both Be Given

There is no meaningful conflict between requiring one specific key and
requiring a full set of keys — `mapping_rule(has_key="id",
has_keys=("name", "email"))` composes to three independent checks. No
guard was added for this.

---

## 4. Value-Level / Per-Key Validation Is Out of Scope

Validating the *type or shape of individual values* inside the dict
(e.g. "key `'age'` must map to a positive integer") requires composing
`HasKey`/`HasKeys` with `Compose` and a per-key rule — left for direct
manual composition rather than added as a parameter here.
"""