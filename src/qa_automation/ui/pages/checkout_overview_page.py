from __future__ import annotations

from decimal import Decimal
from selenium.webdriver.common.by import By

from .base_page import BasePage
from ...framework.utils import parse_price


class CheckoutOverviewPage(BasePage):
    ITEM_TOTAL = (By.CLASS_NAME, "summary_subtotal_label")
    TAX = (By.CLASS_NAME, "summary_tax_label")
    TOTAL = (By.CLASS_NAME, "summary_total_label")
    FINISH_BTN = (By.ID, "finish")

    def item_total_value(self) -> Decimal:
        # "Item total: $29.99"
        text = self.text_of(*self.ITEM_TOTAL)
        return parse_price(text.split(":")[-1])

    def tax_value(self) -> Decimal:
        # "Tax: $2.40"
        text = self.text_of(*self.TAX)
        return parse_price(text.split(":")[-1])

    def total_value(self) -> Decimal:
        # "Total: $32.39"
        text = self.text_of(*self.TOTAL)
        return parse_price(text.split(":")[-1])

    def finish(self) -> None:
        self.click(*self.FINISH_BTN)