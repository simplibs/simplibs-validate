from .FuncContextInfo import FuncContextInfo


_DESIGN_NOTES = """
# Types Sub-Package

## Purpose
The data shapes shared by the helpers of `@log_this`.

## Internal Components Registry

| Component         | Type      | Description                                                              |
| :---------------- | :-------- | :----------------------------------------------------------------------- |
| `FuncContextInfo` | TypedDict | Name and module of a decorated callable, as `get_context_info` returns it. |
"""
