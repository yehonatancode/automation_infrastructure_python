from __future__ import annotations

import random
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from typing import Iterable
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from typing import Any, Mapping
from selenium.webdriver.common.by import By

from src.qa_automation.ui.pages.base_page import BasePage


def random_postal_code_6_digits() -> str:
    # 100000..999999 ensures exactly 6 digits
    return str(random.randint(100000, 999999))


def parse_price(text: str) -> Decimal:
    """
    Parses price text like '$29.99' into Decimal('29.99').
    """
    cleaned = text.strip().replace("$", "")
    return Decimal(cleaned)


def money_sum(values: Iterable[Decimal]) -> Decimal:
    total = sum(values, Decimal("0.00"))
    return total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def approx_equal_money(a: Decimal, b: Decimal, tol: Decimal = Decimal("0.01")) -> bool:
    return abs(a - b) <= tol


@dataclass(frozen=True)
class CheckoutUser:
    first_name: str
    last_name: str
    postal_code: str

    @classmethod
    def from_dict(cls, data: Mapping[str, Any], postal_code: str) -> "CheckoutUser":
        return cls(
            first_name=str(data["first_name"]),
            last_name=str(data["last_name"]),
            postal_code=postal_code,
        )


def dismiss_overlays_with_esc(driver: WebDriver, times: int = 2) -> None:
    """
    Press ESC `times` to dismiss popups/overlays (e.g., an opened inspector/search box,
    modal dialogs, dropdowns) that may interfere with element interactions.

    Usage:
        dismiss_overlays_with_esc(driver)          # presses ESC twice
        dismiss_overlays_with_esc(driver, times=3) # presses ESC three times
    """
    actions = ActionChains(driver)
    for _ in range(times):
        actions.send_keys(Keys.ESCAPE)
    actions.perform()

