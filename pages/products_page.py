from __future__ import annotations

from pages.base_page import BasePage


class ProductsPage(BasePage):
    path = "/products"

    def search(self, query: str):
        self.testid("search-input").fill(query)
        self.click_and_wait_for_navigation("search-submit")
        return self

    def filter_by_category(self, category: str):
        self.testid("category-filter").select_option(category)
        self.click_and_wait_for_navigation("search-submit")
        return self

    def product_cards(self):
        return self.page.get_by_test_id("product-card")

    def product_count(self) -> int:
        return self.product_cards().count()

    def has_no_results(self) -> bool:
        return self.testid("no-results").count() > 0

    def add_to_cart(self, product_id: int, quantity: int = 1):
        if quantity != 1:
            self.testid(f"quantity-input-{product_id}").fill(str(quantity))
        self.click_and_wait_for_navigation(f"add-to-cart-{product_id}")
        return self

    def open_product(self, product_id: int):
        self.click_and_wait_for_navigation(f"product-link-{product_id}")
        return self

    def is_out_of_stock(self, product_id: int) -> bool:
        return self.testid(f"out-of-stock-{product_id}").count() > 0
