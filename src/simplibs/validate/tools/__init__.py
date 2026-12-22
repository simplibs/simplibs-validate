from .override_rules import override_rules
from .validated_type import validated_type


_DESIGN_NOTES = """
# Tools Sub-Package

## Purpose
Helpers that work alongside the validation system: per-parameter rule overrides and
reusable type-annotated validation aliases.

## Internal Components Registry

| Component        | Type     | Description                                                                       |
| :--------------- | :------- | :-------------------------------------------------------------------------------- |
| `override_rules` | Function | Batch-builds the parameter-name -> Rule mapping used as `overrides`.              |
| `validated_type` | Function | Factory for reusable `Annotated` type aliases bound to specific rule sets.        |
| `_validations`   | Folder   | Error raisers of both tools; not exported.                                        |
"""
