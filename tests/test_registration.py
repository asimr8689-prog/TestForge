import pytest

from pages.nav_bar import NavBar
from pages.register_page import RegisterPage
from utils.test_data import SEED_USERNAME, VALID_PASSWORD, unique_email, unique_username


@pytest.mark.smoke
def test_registration_with_valid_data_succeeds(page):
    register_page = RegisterPage(page).goto()
    username = unique_username()
    register_page.register(username, unique_email(), VALID_PASSWORD)

    nav = NavBar(page)
    assert nav.is_logged_in()
    assert nav.logged_in_username == username


@pytest.mark.regression
@pytest.mark.validation
def test_registration_rejects_duplicate_username(page):
    register_page = RegisterPage(page).goto()
    register_page.register(SEED_USERNAME, unique_email(), VALID_PASSWORD)

    assert register_page.has_error("username")
    assert "taken" in register_page.error_for("username").lower()


@pytest.mark.regression
@pytest.mark.validation
def test_registration_rejects_short_username(page):
    register_page = RegisterPage(page).goto()
    register_page.register("ab", unique_email(), VALID_PASSWORD)

    assert register_page.has_error("username")


@pytest.mark.regression
@pytest.mark.validation
def test_registration_rejects_invalid_email(page):
    register_page = RegisterPage(page).goto()
    register_page.register(unique_username(), "not-an-email", VALID_PASSWORD)

    assert register_page.has_error("email")


@pytest.mark.regression
@pytest.mark.validation
def test_registration_rejects_short_password(page):
    register_page = RegisterPage(page).goto()
    register_page.register(unique_username(), unique_email(), "123")

    assert register_page.has_error("password")


@pytest.mark.regression
@pytest.mark.validation
def test_registration_rejects_mismatched_passwords(page):
    register_page = RegisterPage(page).goto()
    register_page.register(
        unique_username(), unique_email(), VALID_PASSWORD, confirm_password="Different123!"
    )

    assert register_page.has_error("confirm_password")
