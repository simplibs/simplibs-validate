from simplibs.validate.decorators.validate_call._constants import BYPASS_PARAM_NAME


def test_the_bypass_parameter_is_called_validate_call_with_a_leading_underscore() -> None:
    assert BYPASS_PARAM_NAME == "_validate_call"


def test_the_bypass_parameter_name_is_a_valid_python_identifier() -> None:
    assert BYPASS_PARAM_NAME.isidentifier()
