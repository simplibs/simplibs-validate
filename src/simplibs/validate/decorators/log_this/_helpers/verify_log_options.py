from typing import Any

# Outers
from .._validations import raise_invalid_log_flag, raise_invalid_level, raise_invalid_logger


def verify_log_options(
    *,
    level: Any,
    log_result: Any,
    log_exceptions: Any,
    logger: Any,
) -> None:
    """Check the options of log_this that do not depend on the decorated function.

    Args:
        level: Must be an int (not a bool).
        log_result: Must be a bool.
        log_exceptions: Must be a bool.
        logger: None, or an object with the methods log_this calls.

    Raises:
        ParamError: For the first option that is not usable.
    """

    # 1. The level
    if isinstance(level, bool) or not isinstance(level, int):
        raise_invalid_level(level)

    # 2. The switches: a text such as "no" would count as True
    for name, value in (("log_result", log_result), ("log_exceptions", log_exceptions)):
        if not isinstance(value, bool):
            raise_invalid_log_flag(name, value)

    # 3. The logger is judged by what is called on it, so a LoggerAdapter or a
    #    logger of another library keeps working
    if logger is not None and not all(
        callable(getattr(logger, method, None)) for method in ("isEnabledFor", "log", "error")
    ):
        raise_invalid_logger(logger)


_DESIGN_NOTES = """
# verify_log_options — Options Checked When log_this Is Applied

## Purpose
Without these checks a wrong value failed at the first call with an unclear error, or, for
a truthy text given to `log_result`, silently logged a result that was meant to stay out.
`exclude` and `max_items` have their own checks, because they need the function or build
something from the value.
"""
