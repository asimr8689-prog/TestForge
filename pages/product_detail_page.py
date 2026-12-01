from __future__ import annotations

from pages.base_page import BasePage


class ProductDetailPage(BasePage):
    def add_to_cart(self, quantity: int = 1):
        if quantity != 1:
            self.testid("detail-quantity-input").fill(str(quantity))
        self.click_and_wait_for_navigation("detail-add-to-cart")
        return self

    @property
    def price_text(self) -> str:
        return self.testid("detail-price").inner_text()
