"""Invalid-input and boundary-condition coverage that doesn't fit neatly into
the feature-specific test modules."""
import pytest

from pages.cart_page import CartPage
from pages.login_page import LoginPage
from pages.products_page import ProductsPage
from pages.register_page import RegisterPage
from utils.test_data import VALID_PASSWORD, unique_email, unique_username


@pytest.mark.regression
@pytest.mark.validation
def test_registration_rejects_empty_form(page):
    register_page = RegisterPage(page).goto()
    register_page.register("", "", "")

    assert register_page.has_error("username")
    assert register_page.has_error("email")
    assert register_page.has_error("password")


@pytest.mark.regression
@pytest.mark.validation
def test_login_rejects_empty_credentials(page):
    login_page = LoginPage(page).goto()
    login_page.login("", "")

    assert login_page.has_error()


@pytest.mark.regression
@pytest.mark.validation
def test_registration_boundary_minimum_username_length(page):
    # Exactly 3 characters is the documented minimum and should succeed.
    register_page = RegisterPage(page).goto()
    register_page.register("abc", unique_email(), VALID_PASSWORD)

    assert not register_page.has_error("username")


@pytest.mark.regression
@pytest.mark.validation
def test_registration_boundary_password_exactly_minimum_length(page):
    # Exactly 8 characters is the documented minimum and should succeed.
    register_page = RegisterPage(page).goto()
    register_page.register(unique_username(), unique_email(), "12345678")

    assert not register_page.has_error("password")


@pytest.mark.regression
def test_search_with_special_characters_does_not_error(page):
    products_page = ProductsPage(page).goto()
    products_page.search("<script>alert(1)</script>")

    # The app should render harmlessly (no results), not raise a server error.
    assert products_page.has_no_results()


@pytest.mark.regression
def test_cart_quantity_cannot_exceed_available_stock(page):
    products_page = ProductsPage(page).goto()
    # Mechanical Keyboard has 8 in stock; request far more than available.
    products_page.add_to_cart(product_id=2, quantity=999)

    cart_page = CartPage(page).goto()
    # Server clamps the quantity to the available stock (8), never over-sells.
    assert cart_page.subtotal_amount(2) <= 79.99 * 8 + 0.01


@pytest.mark.regression
def test_negative_cart_quantity_is_treated_as_removal(page):
    products_page = ProductsPage(page).goto()
    products_page.add_to_cart(product_id=1)

    cart_page = CartPage(page).goto()
    cart_page.update_quantity(product_id=1, quantity=-5)

    assert cart_page.is_empty()
