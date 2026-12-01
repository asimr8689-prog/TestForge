"""
Centralized configuration for the TestForge automation framework.

Every setting can be overridden with an environment variable, which keeps the
framework CI-friendly (GitHub Actions sets BASE_URL/HEADLESS/BROWSER) without
needing code changes for local vs. CI execution.
"""
from __future__ import annotations

import os
from dataclasses import dataclass


def _env_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


@dataclass(frozen=True)
class Settings:
    base_url: str = os.getenv("BASE_URL", "http://127.0.0.1:5000")
    browser_name: str = os.getenv("BROWSER", "chromium")  # chromium | firefox | webkit
    headless: bool = _env_bool("HEADLESS", True)
    slow_mo_ms: int = int(os.getenv("SLOW_MO_MS", "0"))
    default_timeout_ms: int = int(os.getenv("DEFAULT_TIMEOUT_MS", "5000"))
    navigation_timeout_ms: int = int(os.getenv("NAVIGATION_TIMEOUT_MS", "10000"))
    screenshots_dir: str = os.getenv("SCREENSHOTS_DIR", "screenshots")
    reports_dir: str = os.getenv("REPORTS_DIR", "reports")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    app_host: str = os.getenv("APP_HOST", "127.0.0.1")
    app_port: int = int(os.getenv("APP_PORT", "5000"))


settings = Settings()
