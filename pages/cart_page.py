from __future__ import annotations

from pages.base_page import BasePage


class CartPage(BasePage):
    path = "/cart"

    def is_empty(self) -> bool:
        return self.testid("cart-empty").count() > 0

    def update_quantity(self, product_id: int, quantity: int):
        self.testid(f"cart-qty-{product_id}").fill(str(quantity))
        self.click_and_wait_for_navigation(f"cart-update-{product_id}")
        return self

    def remove_item(self, product_id: int):
        self.click_and_wait_for_navigation(f"cart-remove-{product_id}")
        return self

    @property
    def total_text(self) -> str:
        return self.testid("cart-total").inner_text()

    def total_amount(self) -> float:
        text = self.total_text  # "Total: $123.45"
        return float(text.split("$")[-1])

    def subtotal_amount(self, product_id: int) -> float:
        text = self.testid(f"cart-subtotal-{product_id}").inner_text()
        return float(text.split("$")[-1])

    def proceed_to_checkout(self):
        self.click_and_wait_for_navigation("proceed-to-checkout")
        return self

    def row_exists(self, product_id: int) -> bool:
        return self.page.get_by_test_id(f"cart-row-{product_id}").count() > 0
