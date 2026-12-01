from __future__ import annotations

from pages.base_page import BasePage


class CheckoutPage(BasePage):
    path = "/checkout"

    def fill_details(
        self, full_name: str, address: str, city: str, zip_code: str, payment_method: str = "card"
    ):
        self.testid("checkout-full-name").fill(full_name)
        self.testid("checkout-address").fill(address)
        self.testid("checkout-city").fill(city)
        self.testid("checkout-zip").fill(zip_code)
        self.testid("checkout-payment-method").select_option(payment_method)
        return self

    def place_order(self):
        self.click_and_wait_for_navigation("place-order")
        return self

    def error_for(self, field: str) -> str:
        locator = self.testid(f"error-{field}")
        return locator.inner_text() if locator.count() else ""

    def has_error(self, field: str) -> bool:
        return self.testid(f"error-{field}").count() > 0
