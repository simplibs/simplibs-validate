import pytest

from simplibs.exception import ParamError
from simplibs.validate.exceptions import SimplibsValidateError
from simplibs.validate.decorators.log_this._validations import raise_invalid_log_flag


def test_raise_invalid_log_flag() -> None:
    with pytest.raises(ParamError) as info:
        raise_invalid_log_flag("log_result", "no")
    assert info.value.error_name == "LOG_THIS_INVALID_FLAG_ERROR"
    assert isinstance(info.value, SimplibsValidateError)
    assert isinstance(info.value, TypeError)
