from .SimplibsValidateError import SimplibsValidateError


_DESIGN_NOTES = """
# Exceptions Sub-Package

## Purpose
The exception classes owned by simplibs-validate itself. Today that is the
origin marker mixed into every error card the library raises.

## Internal Components Registry

| Component               | Type  | Description                                                                    |
| :---------------------- | :---- | :----------------------------------------------------------------------------- |
| `SimplibsValidateError` | Class | Marker of every exception raised by simplibs-validate (inherits `Exception`).  |
"""
