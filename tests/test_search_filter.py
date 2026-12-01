import pytest

from pages.products_page import ProductsPage


@pytest.mark.smoke
def test_search_by_name_returns_matching_products(page):
    products_page = ProductsPage(page).goto()
    products_page.search("keyboard")

    assert products_page.product_count() == 1


@pytest.mark.regression
def test_search_with_no_matches_shows_empty_state(page):
    products_page = ProductsPage(page).goto()
    products_page.search("nonexistent-product-xyz")

    assert products_page.has_no_results()
    assert products_page.product_count() == 0


@pytest.mark.regression
def test_filter_by_category_narrows_results(page):
    products_page = ProductsPage(page).goto()
    products_page.filter_by_category("Audio")

    count = products_page.product_count()
    assert count == 2  # Headphones + Speaker from the seed catalog


@pytest.mark.regression
def test_search_is_case_insensitive(page):
    products_page = ProductsPage(page).goto()
    products_page.search("MOUSE")

    assert products_page.product_count() == 1


@pytest.mark.regression
def test_combining_search_and_category_filter(page):
    products_page = ProductsPage(page).goto()
    products_page.search("Desk")
    products_page.filter_by_category("Office")

    assert products_page.product_count() >= 1
