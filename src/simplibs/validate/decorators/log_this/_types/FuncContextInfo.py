from typing import TypedDict


class FuncContextInfo(TypedDict):
    """Safe execution metadata of a decorated callable.

    Attributes:
        name: The qualified name of the callable.
        module: The module the callable was defined in, or None if it has none.
    """

    name: str
    module: str | None


_DESIGN_NOTES = """
# FuncContextInfo — Metadata of a Decorated Callable

## Purpose
The shape of what `get_context_info` returns and `log_this` keeps for its log records.

## Why a TypedDict
It is plain data that is read by key and never has behaviour, and it is created on
every decoration, so a dict with a declared shape costs nothing and still lets a type
checker see the two keys. It lives in `_types/` because it is not the logic of any one
helper — `get_context_info` produces it and the decorator consumes it.
"""
