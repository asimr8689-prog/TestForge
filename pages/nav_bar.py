from __future__ import annotations

from playwright.sync_api import Page


class NavBar:
    """Helper for header/nav assertions shared across many tests."""

    def __init__(self, page: Page):
        self.page = page

    def is_logged_in(self) -> bool:
        return self.page.locator("#nav-username").count() > 0

    @property
    def logged_in_username(self) -> str:
        text = self.page.locator("#nav-username").inner_text()
        return text.replace("Hi,", "").strip()

    def logout(self):
        with self.page.expect_navigation():
            self.page.click("#nav-logout")

    @property
    def cart_count(self) -> int:
        text = self.page.locator("#nav-cart").inner_text()  # "Cart (N)"
        return int(text.split("(")[-1].rstrip(")"))
