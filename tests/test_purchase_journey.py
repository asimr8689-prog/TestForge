"""End-to-end happy-path journey: register -> browse -> search -> cart -> checkout -> confirmation.

This is the single scenario most worth running on every change, so it carries
both the smoke and regression markers.
"""
import pytest

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.confirmation_page import ConfirmationPage
from pages.nav_bar import NavBar
from pages.products_page import ProductsPage
from pages.register_page import RegisterPage
from utils.test_data import (
    VALID_CHECKOUT_DETAILS,
    VALID_PASSWORD,
    unique_email,
    unique_username,
)


@pytest.mark.smoke
@pytest.mark.regression
def test_complete_purchase_journey(page):
    username = unique_username("journey")

    # 1. Register a new account
    RegisterPage(page).goto().register(username, unique_email("journey"), VALID_PASSWORD)
    assert NavBar(page).is_logged_in()

    # 2. Browse and search the catalog
    products_page = ProductsPage(page).goto()
    products_page.search("keyboard")
    assert products_page.product_count() == 1

    # 3. Add the found item plus a second item to the cart
    products_page.add_to_cart(product_id=2, quantity=2)  # Mechanical Keyboard
    ProductsPage(page).goto().add_to_cart(product_id=6)  # Standing Desk Mat

    nav = NavBar(page)
    assert nav.cart_count == 3

    # 4. Review the cart totals
    cart_page = CartPage(page).goto()
    expected_total = round(79.99 * 2 + 29.99, 2)
    assert cart_page.total_amount() == pytest.approx(expected_total, abs=0.01)

    # 5. Checkout
    cart_page.proceed_to_checkout()
    checkout_page = CheckoutPage(page)
    checkout_page.fill_details(**VALID_CHECKOUT_DETAILS)
    checkout_page.place_order()

    # 6. Confirm the order and that the cart is now empty
    confirmation = ConfirmationPage(page)
    assert confirmation.is_displayed()
    assert "ORD-" in confirmation.order_id_text

    cart_page = CartPage(page).goto()
    assert cart_page.is_empty()
