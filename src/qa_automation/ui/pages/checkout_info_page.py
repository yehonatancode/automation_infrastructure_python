from __future__ import annotations

from selenium.webdriver.common.by import By
from .base_page import BasePage
from ...framework.utils import CheckoutUser


class CheckoutInfoPage(BasePage):
    FIRST_NAME = (By.ID, "first-name")
    LAST_NAME = (By.ID, "last-name")
    POSTAL_CODE = (By.ID, "postal-code")
    CONTINUE_BTN = (By.ID, "continue")

    def fill_and_continue(self, user: CheckoutUser) -> None:
        self.type(*self.FIRST_NAME, text=user.first_name)
        self.type(*self.LAST_NAME, text=user.last_name)
        self.type(*self.POSTAL_CODE, text=user.postal_code)
        self.click(*self.CONTINUE_BTN)