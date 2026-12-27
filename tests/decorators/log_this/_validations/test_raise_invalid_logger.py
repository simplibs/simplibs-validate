import pytest

from simplibs.exception import ParamError
from simplibs.validate.exceptions import SimplibsValidateError
from simplibs.validate.decorators.log_this._validations import raise_invalid_logger


def test_raise_invalid_logger() -> None:
    with pytest.raises(ParamError) as info:
        raise_invalid_logger("x")
    assert info.value.error_name == "LOG_THIS_INVALID_LOGGER_ERROR"
    assert isinstance(info.value, SimplibsValidateError)
    assert isinstance(info.value, TypeError)
