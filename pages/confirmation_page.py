from __future__ import annotations

from pages.base_page import BasePage


class ConfirmationPage(BasePage):
    def is_displayed(self) -> bool:
        return self.testid("confirmation-heading").count() > 0

    @property
    def order_id_text(self) -> str:
        return self.testid("confirmation-order-id").inner_text()

    def continue_shopping(self):
        self.click_and_wait_for_navigation("continue-shopping")
        return self
