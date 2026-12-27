import pytest

from simplibs.exception import ParamError
from simplibs.validate.exceptions import SimplibsValidateError
from simplibs.validate.decorators.log_this._validations import raise_not_loggable


def test_raise_not_loggable() -> None:
    with pytest.raises(ParamError) as info:
        raise_not_loggable(42)
    assert info.value.error_name == "LOG_THIS_NOT_CALLABLE_ERROR"
    assert isinstance(info.value, SimplibsValidateError)
    assert isinstance(info.value, TypeError)
