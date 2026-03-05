from __future__ import annotations

from selenium.webdriver.common.by import By
from .base_page import BasePage


class CartPage(BasePage):
    CHECKOUT_BTN = (By.ID, "checkout")

    def remove_item_by_name(self, name: str) -> None:
        name_xpath = f"//div[@class='inventory_item_name' and normalize-space()='{name}']"
        remove_btn_xpath = (
            f"{name_xpath}/ancestor::div[@class='cart_item']"
            f"//button[contains(@id,'remove')]"
        )
        self.click(By.XPATH, remove_btn_xpath)

    def checkout(self) -> None:
        self.click(*self.CHECKOUT_BTN)