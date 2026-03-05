from __future__ import annotations

from selenium.webdriver.common.by import By
from .base_page import BasePage


class CheckoutCompletePage(BasePage):
    COMPLETE_HEADER = (By.CLASS_NAME, "complete-header")

    def confirmation_message(self) -> str:
        return self.text_of(*self.COMPLETE_HEADER)