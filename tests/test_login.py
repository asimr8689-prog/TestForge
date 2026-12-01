import pytest

from pages.login_page import LoginPage
from pages.nav_bar import NavBar
from utils.test_data import SEED_PASSWORD, SEED_USERNAME


@pytest.mark.smoke
@pytest.mark.ui
def test_login_with_valid_credentials_succeeds(page):
    login_page = LoginPage(page).goto()
    login_page.login(SEED_USERNAME, SEED_PASSWORD)

    nav = NavBar(page)
    assert nav.is_logged_in()
    assert nav.logged_in_username == SEED_USERNAME


@pytest.mark.smoke
@pytest.mark.validation
def test_login_with_invalid_password_shows_error(page):
    login_page = LoginPage(page).goto()
    login_page.login(SEED_USERNAME, "WrongPassword!")

    assert login_page.has_error()
    assert "invalid" in login_page.error_message.lower()
    assert not NavBar(page).is_logged_in()


@pytest.mark.regression
@pytest.mark.validation
def test_login_with_unknown_username_shows_error(page):
    login_page = LoginPage(page).goto()
    login_page.login("no_such_user", "whatever123")

    assert login_page.has_error()


@pytest.mark.regression
def test_logout_clears_session(page):
    login_page = LoginPage(page).goto()
    login_page.login(SEED_USERNAME, SEED_PASSWORD)
    nav = NavBar(page)
    assert nav.is_logged_in()

    nav.logout()
    assert not NavBar(page).is_logged_in()
