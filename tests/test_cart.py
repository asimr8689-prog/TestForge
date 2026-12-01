import pytest

from pages.cart_page import CartPage
from pages.nav_bar import NavBar
from pages.products_page import ProductsPage


@pytest.mark.smoke
def test_add_single_item_to_cart(page):
    products_page = ProductsPage(page).goto()
    products_page.add_to_cart(product_id=1)

    nav = NavBar(page)
    assert nav.cart_count == 1

    cart_page = CartPage(page).goto()
    assert cart_page.row_exists(1)


@pytest.mark.regression
def test_adding_multiple_quantities_updates_total(page):
    products_page = ProductsPage(page).goto()
    products_page.add_to_cart(product_id=1, quantity=3)  # Wireless Mouse $24.99 x3

    cart_page = CartPage(page).goto()
    assert cart_page.subtotal_amount(1) == pytest.approx(74.97, abs=0.01)


@pytest.mark.regression
def test_adding_two_different_products_sums_total(page):
    products_page = ProductsPage(page).goto()
    products_page.add_to_cart(product_id=1)  # $24.99
    products_page.add_to_cart(product_id=3)  # $34.50

    cart_page = CartPage(page).goto()
    assert cart_page.total_amount() == pytest.approx(59.49, abs=0.01)


@pytest.mark.regression
def test_updating_quantity_recalculates_subtotal(page):
    products_page = ProductsPage(page).goto()
    products_page.add_to_cart(product_id=1)

    cart_page = CartPage(page).goto()
    cart_page.update_quantity(product_id=1, quantity=4)
    assert cart_page.subtotal_amount(1) == pytest.approx(99.96, abs=0.01)


@pytest.mark.smoke
def test_removing_item_empties_cart(page):
    products_page = ProductsPage(page).goto()
    products_page.add_to_cart(product_id=1)

    cart_page = CartPage(page).goto()
    cart_page.remove_item(1)

    assert cart_page.is_empty()
    assert NavBar(page).cart_count == 0


@pytest.mark.regression
def test_setting_quantity_to_zero_removes_item(page):
    products_page = ProductsPage(page).goto()
    products_page.add_to_cart(product_id=2)

    cart_page = CartPage(page).goto()
    cart_page.update_quantity(product_id=2, quantity=0)

    assert cart_page.is_empty()


@pytest.mark.regression
def test_cannot_add_out_of_stock_product(page):
    products_page = ProductsPage(page).goto()
    assert products_page.is_out_of_stock(5)  # Bluetooth Speaker has 0 stock
