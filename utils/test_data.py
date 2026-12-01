"""Reusable test data generators and constants.

Keeping generated values (like unique usernames) here avoids test flakiness
caused by hard-coded values colliding across test runs against the same
in-memory app state.
"""
from __future__ import annotations

import random
import string
import time


def unique_username(prefix: str = "user") -> str:
    suffix = "".join(random.choices(string.ascii_lowercase + string.digits, k=6))
    return f"{prefix}_{int(time.time())}_{suffix}"


def unique_email(prefix: str = "user") -> str:
    return f"{unique_username(prefix)}@example.com"


VALID_PASSWORD = "Password123!"
SEED_USERNAME = "testuser"
SEED_PASSWORD = "Password123!"

VALID_CHECKOUT_DETAILS = {
    "full_name": "Jamie Rivera",
    "address": "742 Evergreen Terrace",
    "city": "Springfield",
    "zip_code": "12345",
}

INVALID_CHECKOUT_DETAILS = {
    "full_name": "J",
    "address": "N/A",
    "city": "",
    "zip_code": "abc",
}
