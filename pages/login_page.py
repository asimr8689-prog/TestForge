from __future__ import annotations

from pages.base_page import BasePage


class LoginPage(BasePage):
    path = "/login"

    def login(self, username: str, password: str):
        self.testid("login-username").fill(username)
        self.testid("login-password").fill(password)
        self.click_and_wait_for_navigation("login-submit")
        return self

    @property
    def error_message(self) -> str:
        locator = self.testid("login-error")
        return locator.inner_text() if locator.count() else ""

    def has_error(self) -> bool:
        return self.testid("login-error").count() > 0

    def go_to_register(self):
        with self.page.expect_navigation():
            self.page.click("#link-to-register")
