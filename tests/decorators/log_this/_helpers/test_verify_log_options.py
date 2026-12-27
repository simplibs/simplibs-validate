import logging

import pytest

from simplibs.exception import ParamError
from simplibs.validate.decorators.log_this._helpers import verify_log_options

VALID = {"level": logging.INFO, "log_result": True, "log_exceptions": False, "logger": None}


@pytest.mark.parametrize("logger", [None, logging.getLogger("x"), logging.LoggerAdapter(logging.getLogger("x"), {})])
def test_valid(logger) -> None:
    verify_log_options(**{**VALID, "logger": logger})


@pytest.mark.parametrize(("option", "value", "error_name"), [
    ("level", "INFO", "LOG_THIS_INVALID_LEVEL_ERROR"),
    ("level", True, "LOG_THIS_INVALID_LEVEL_ERROR"),
    ("log_result", "no", "LOG_THIS_INVALID_FLAG_ERROR"),
    ("log_exceptions", 0, "LOG_THIS_INVALID_FLAG_ERROR"),
    ("logger", "root", "LOG_THIS_INVALID_LOGGER_ERROR"),
])
def test_invalid(option, value, error_name) -> None:
    with pytest.raises(ParamError) as info:
        verify_log_options(**{**VALID, option: value})
    assert info.value.error_name == error_name
