from __future__ import annotations

from decimal import Decimal
from selenium.webdriver.common.by import By

from .base_page import BasePage
from ...framework.utils import parse_price


class InventoryPage(BasePage):
    CART_ICON = (By.CLASS_NAME, "shopping_cart_link")

    def add_product_by_name(self, name: str) -> None:
        # Each inventory item: name + button. We locate by item name then go up to its container.
        name_xpath = f"//div[@class='inventory_item_name ' and normalize-space()='{name}']"
        add_btn_xpath = (
            f"{name_xpath}/ancestor::div[@class='inventory_item']"
            f"//button[contains(@id,'add-to-cart')]"
        )
        self.click(By.XPATH, add_btn_xpath)

    def price_for_product(self, name: str) -> Decimal:
        name_xpath = f"//div[@class='inventory_item_name ' and normalize-space()='{name}']"
        price_xpath = (
            f"{name_xpath}/ancestor::div[@class='inventory_item']"
            f"//div[@class='inventory_item_price']"
        )
        text = self.text_of(By.XPATH, price_xpath)
        return parse_price(text)

    def go_to_cart(self) -> None:
        self.click(*self.CART_ICON)