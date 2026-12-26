from simplibs.exception.testing import assert_exception_origin


def test_every_card_names_the_library_as_its_origin() -> None:
    assert_exception_origin(
        "simplibs.validate",
        # A tool for testing a user's type: its `@validate_call` must not claim the error for this library.
        # It raises no card of its own, so no other check is lost with it.
        exclude=("testing/assert_type_validate_call_integration.py",),
    )
