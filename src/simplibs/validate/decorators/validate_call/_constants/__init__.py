from .BYPASS_PARAM_NAME import BYPASS_PARAM_NAME


_DESIGN_NOTES = """
# Constants Sub-Package

## Purpose
The constants shared by the helpers of `@validate_call`. They live in a folder of their
own, so a helper imports a constant from here and not from a sibling logic file.

## Internal Components Registry

| Component           | Type     | Description                                                                        |
| :------------------ | :------- | :--------------------------------------------------------------------------------- |
| `BYPASS_PARAM_NAME` | Constant | Canonical name of the reserved per-call bypass parameter ("_validate_call").       |
"""
