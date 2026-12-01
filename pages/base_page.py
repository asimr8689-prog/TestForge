"""Base Page Object: shared helpers every page object builds on."""
from __future__ import annotations

from playwright.sync_api import Page, expect

from config.settings import settings


class BasePage:
    path: str = "/"

    def __init__(self, page: Page):
        self.page = page

    # -- navigation -----------------------------------------------------
    def goto(self, path: str | None = None):
        target = path if path is not None else self.path
        self.page.goto(f"{settings.base_url}{target}")
        return self

    @property
    def url(self) -> str:
        return self.page.url

    # -- common waits -----------------------------------------------------
    def wait_for_selector(self, selector: str, timeout: int | None = None):
        self.page.wait_for_selector(selector, timeout=timeout or settings.default_timeout_ms)

    def testid(self, name: str):
        """Returns a locator for a data-testid, the framework's preferred
        selector strategy because it is resilient to copy/markup changes."""
        return self.page.get_by_test_id(name)

    def expect_visible(self, name: str):
        locator = self.testid(name)
        expect(locator).to_be_visible(timeout=settings.default_timeout_ms)
        return locator

    def click_and_wait_for_navigation(self, testid: str):
        """Clicks a control that is expected to trigger a full-page navigation
        (a form submit or a plain link) and blocks until that navigation has
        finished loading.

        Plain `.click()` does not guarantee the resulting page has loaded by
        the time it returns, and `.count()`/property-style checks on the new
        page do not retry the way `expect()` assertions do. Without this,
        immediate post-click assertions (e.g. "is the validation error
        visible?") can race the server round-trip and flake intermittently.
        """
        with self.page.expect_navigation():
            self.testid(testid).click()
