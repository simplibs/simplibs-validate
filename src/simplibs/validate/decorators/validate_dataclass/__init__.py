from .validate_dataclass import validate_dataclass


_DESIGN_NOTES = """
# Validate Dataclass Sub-Package

## Purpose
Provides the `@validate_dataclass` class decorator, which validates every field of a
dataclass against its type annotations during instance construction.

## Internal Components Registry

| Component            | Type      | Description                                                                |
| :------------------- | :-------- | :------------------------------------------------------------------------- |
| `validate_dataclass` | Decorator | Decorates a dataclass to validate constructor arguments on instantiation.  |
| `_helpers`           | Folder    | Context string and `default_factory` lookup; not exported.                 |
| `_validations`       | Folder    | Error raiser of the decorator; not exported.                               |
"""
