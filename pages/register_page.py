from __future__ import annotations

from pages.base_page import BasePage


class RegisterPage(BasePage):
    path = "/register"

    def register(self, username: str, email: str, password: str, confirm_password: str | None = None):
        self.testid("register-username").fill(username)
        self.testid("register-email").fill(email)
        self.testid("register-password").fill(password)
        self.testid("register-confirm-password").fill(
            confirm_password if confirm_password is not None else password
        )
        self.click_and_wait_for_navigation("register-submit")
        return self

    def error_for(self, field: str) -> str:
        locator = self.testid(f"error-{field}")
        return locator.inner_text() if locator.count() else ""

    def has_error(self, field: str) -> bool:
        return self.testid(f"error-{field}").count() > 0
