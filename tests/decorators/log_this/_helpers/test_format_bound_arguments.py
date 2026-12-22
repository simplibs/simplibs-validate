import inspect
from simplibs.validate.decorators.log_this._helpers import build_repr_func, format_bound_arguments


def dummy_function(name: str, age: int, password: str = "secret") -> None:
    pass


def test_format_bound_arguments_basic() -> None:
    sig = inspect.signature(dummy_function)
    bound = sig.bind("chris", 30, "secret")
    bound.apply_defaults()

    result = format_bound_arguments(bound, exclude=())
    assert result == "name='chris', age=30, password='secret'"


def test_format_bound_arguments_with_masking() -> None:
    sig = inspect.signature(dummy_function)
    bound = sig.bind("chris", 30, "secret")
    bound.apply_defaults()

    result = format_bound_arguments(bound, exclude=("password",))
    assert result == "name='chris', age=30, password=***"


def test_format_bound_arguments_args_kwargs() -> None:
    def variadic_function(*args: int, **kwargs: str) -> None:
        pass

    sig = inspect.signature(variadic_function)
    bound = sig.bind(1, 2, key="val")
    bound.apply_defaults()

    result = format_bound_arguments(bound, exclude=())
    assert result == "args=(1, 2), kwargs={'key': 'val'}"


def test_format_bound_arguments_uses_given_repr_func() -> None:
    sig = inspect.signature(dummy_function)
    bound = sig.bind("chris", 30)
    bound.apply_defaults()

    result = format_bound_arguments(bound, exclude=(), repr_func=lambda value: f"<{value}>")
    assert result == "name=<chris>, age=<30>, password=<secret>"


def test_format_bound_arguments_masked_value_never_reaches_repr_func() -> None:
    rendered: list[object] = []

    def spy(value: object) -> str:
        rendered.append(value)
        return repr(value)

    sig = inspect.signature(dummy_function)
    bound = sig.bind("chris", 30, "secret")
    bound.apply_defaults()

    format_bound_arguments(bound, exclude=("password",), repr_func=spy)
    assert "secret" not in rendered
    assert rendered == ["chris", 30]


def test_format_bound_arguments_with_bounded_repr() -> None:
    def collect(root: str, paths: list[int]) -> None:
        pass

    sig = inspect.signature(collect)
    bound = sig.bind("/p", list(range(1000)))
    bound.apply_defaults()

    result = format_bound_arguments(bound, exclude=(), repr_func=build_repr_func(2))
    assert result == "root='/p', paths=[0, 1, ...] (1000 items)"


# ============================================================================
# Masking inside **kwargs
# ============================================================================

def _bound(func, *args, **kwargs):
    bound = inspect.signature(func).bind(*args, **kwargs)
    bound.apply_defaults()
    return bound


def login(user: str, **credentials: str) -> None:
    pass


def test_format_bound_arguments_masks_keys_inside_var_keyword() -> None:
    result = format_bound_arguments(_bound(login, "chris", password="SECRET", token="abc"), exclude=("password",))

    assert result == "user='chris', credentials={'password': ***, 'token': 'abc'}"
    assert "SECRET" not in result


def test_format_bound_arguments_masks_every_matching_key() -> None:
    result = format_bound_arguments(
        _bound(login, "chris", password="S1", token="S2"), exclude=("password", "token"),
    )

    assert result == "user='chris', credentials={'password': ***, 'token': ***}"


def test_format_bound_arguments_var_keyword_without_excluded_key_is_unchanged() -> None:
    result = format_bound_arguments(_bound(login, "chris", token="abc"), exclude=("password",))

    assert result == "user='chris', credentials={'token': 'abc'}"


def test_format_bound_arguments_does_not_touch_the_callers_dict() -> None:
    original = {"password": "SECRET"}
    bound = _bound(login, "chris", **original)

    format_bound_arguments(bound, exclude=("password",))

    assert original == {"password": "SECRET"}
    assert bound.arguments["credentials"] == {"password": "SECRET"}


def test_format_bound_arguments_masked_kwargs_value_never_reaches_repr_func() -> None:
    rendered: list[str] = []

    def spy(value: object) -> str:
        rendered.append(repr(value))
        return repr(value)

    format_bound_arguments(_bound(login, "chris", password="SECRET"), exclude=("password",), repr_func=spy)

    assert all("SECRET" not in text for text in rendered)


def test_format_bound_arguments_accepts_a_frozenset_exclude() -> None:
    result = format_bound_arguments(_bound(login, "chris", password="S"), exclude=frozenset({"password"}))

    assert result == "user='chris', credentials={'password': ***}"
