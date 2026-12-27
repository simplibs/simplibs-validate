import pytest

from simplibs.exception import ParamError
from simplibs.validate.exceptions import SimplibsValidateError
from simplibs.validate.validators.rules._validations import raise_invalid_has_keys


def test_raise_invalid_has_keys() -> None:
    with pytest.raises(ParamError) as info:
        raise_invalid_has_keys("ab")
    assert info.value.error_name == "MAPPING_RULE_INVALID_HAS_KEYS_ERROR"
    assert isinstance(info.value, SimplibsValidateError)
    assert isinstance(info.value, TypeError)
