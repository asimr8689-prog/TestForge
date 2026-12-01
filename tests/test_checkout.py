import pytest

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.confirmation_page import ConfirmationPage
from pages.login_page import LoginPage
from pages.products_page import ProductsPage
from utils.test_data import (
    INVALID_CHECKOUT_DETAILS,
    SEED_PASSWORD,
    SEED_USERNAME,
    VALID_CHECKOUT_DETAILS,
)


def _login_and_add_item(page):
    LoginPage(page).goto().login(SEED_USERNAME, SEED_PASSWORD)
    ProductsPage(page).goto().add_to_cart(product_id=1)


@pytest.mark.regression
def test_checkout_requires_login(page):
    ProductsPage(page).goto().add_to_cart(product_id=1)
    CheckoutPage(page).goto()

    assert "/login" in page.url


@pytest.mark.regression
def test_checkout_with_empty_cart_shows_warning(page):
    LoginPage(page).goto().login(SEED_USERNAME, SEED_PASSWORD)
    CheckoutPage(page).goto()

    assert page.get_by_test_id("empty-checkout-warning").is_visible()


@pytest.mark.smoke
def test_checkout_with_valid_details_succeeds(page):
    _login_and_add_item(page)
    checkout_page = CheckoutPage(page).goto()
    checkout_page.fill_details(**VALID_CHECKOUT_DETAILS)
    checkout_page.place_order()

    confirmation = ConfirmationPage(page)
    assert confirmation.is_displayed()


@pytest.mark.regression
@pytest.mark.validation
def test_checkout_rejects_invalid_details(page):
    _login_and_add_item(page)
    checkout_page = CheckoutPage(page).goto()
    checkout_page.fill_details(**INVALID_CHECKOUT_DETAILS)
    checkout_page.place_order()

    assert checkout_page.has_error("full_name")
    assert checkout_page.has_error("city")
    assert checkout_page.has_error("zip_code")


@pytest.mark.regression
def test_successful_checkout_empties_cart(page):
    _login_and_add_item(page)
    checkout_page = CheckoutPage(page).goto()
    checkout_page.fill_details(**VALID_CHECKOUT_DETAILS)
    checkout_page.place_order()

    cart_page = CartPage(page).goto()
    assert cart_page.is_empty()
