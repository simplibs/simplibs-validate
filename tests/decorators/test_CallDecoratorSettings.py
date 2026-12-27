from simplibs.validate import CallDecoratorSettings


def test_fields_in_order() -> None:
    settings = CallDecoratorSettings({"a": 1}, None)
    assert CallDecoratorSettings._fields == ("validate_call", "log_this")
    assert settings.validate_call == {"a": 1}
    assert settings.log_this is None
