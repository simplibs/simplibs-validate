from simplibs.validate.decorators.log_this._types import FuncContextInfo


def test_the_context_info_declares_exactly_a_name_and_a_module() -> None:
    assert FuncContextInfo.__annotations__ == {"name": str, "module": str | None}


def test_the_context_info_is_a_plain_dict_at_run_time() -> None:
    info: FuncContextInfo = {"name": "work", "module": None}

    assert isinstance(info, dict)
