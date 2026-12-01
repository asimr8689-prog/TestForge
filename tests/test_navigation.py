import pytest

from config.settings import settings
from pages.base_page import BasePage
from pages.products_page import ProductsPage


@pytest.mark.smoke
def test_home_redirects_to_products(page):
    BasePage(page).goto("/")
    assert "/products" in page.url


@pytest.mark.smoke
def test_products_page_loads_with_catalog(page):
    products_page = ProductsPage(page).goto()
    assert products_page.product_count() > 0


@pytest.mark.regression
def test_navigating_to_product_detail_shows_correct_product(page):
    products_page = ProductsPage(page).goto()
    products_page.open_product(1)

    assert page.url.endswith("/product/1")
    assert page.get_by_test_id("product-detail").is_visible()


@pytest.mark.regression
def test_unknown_product_returns_not_found(page):
    response = page.goto(f"{settings.base_url}/product/9999")
    assert response.status == 404


@pytest.mark.regression
def test_nav_links_are_present_on_every_page(page):
    ProductsPage(page).goto()
    for testid in ["nav-products", "nav-cart"]:
        assert page.locator(f"#{testid}").is_visible()
