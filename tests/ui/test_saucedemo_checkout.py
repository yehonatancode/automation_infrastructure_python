from __future__ import annotations

from decimal import Decimal

import pytest
from selenium.webdriver.common.by import By
from src.qa_automation.framework.test_data_loader import load_json_test_data

from src.qa_automation.framework.utils import (
    CheckoutUser,
    approx_equal_money,
    money_sum,
    random_postal_code_6_digits,
)
from src.qa_automation.ui.pages.cart_page import CartPage
from src.qa_automation.ui.pages.checkout_complete_page import CheckoutCompletePage
from src.qa_automation.ui.pages.checkout_info_page import CheckoutInfoPage
from src.qa_automation.ui.pages.checkout_overview_page import CheckoutOverviewPage
from src.qa_automation.ui.pages.inventory_page import InventoryPage
from src.qa_automation.ui.pages.login_page import LoginPage


# ---------- Constants (avoid magic values / improve maintainability) ----------
STANDARD_USER = "standard_user"
STANDARD_PASS = "secret_sauce"

PRODUCTS_TO_ADD = (
    "Sauce Labs Backpack",
    "Sauce Labs Bolt T-Shirt",
    "Sauce Labs Onesie",
)
PRODUCT_TO_REMOVE = "Sauce Labs Bolt T-Shirt"

INVENTORY_LIST_CSS = ".inventory_list"

EXPECTED_CONFIRMATION_MSG = "Thank you for your order!"

# Tax on SauceDemo is ~8%; we assert by truncation
EXPECTED_TAX_PCT_TRUNCATED = 8
ONE_HUNDRED = Decimal("100")


@pytest.mark.ui
def test_saucedemo_checkout(driver, base_ui_url: str) -> None:
    """
    End-to-end checkout flow:
      - Login
      - Add 3 items
      - Remove 1 item in cart
      - Checkout
      - Validate item total, tax%, total, and completion message
    """

    # ---------------- GIVEN: logged-in inventory page ----------------
    login = LoginPage(driver)
    login.open(base_ui_url)
    login.login(username=STANDARD_USER, password=STANDARD_PASS)

    inventory = InventoryPage(driver)
    inventory.find(By.CSS_SELECTOR, INVENTORY_LIST_CSS)

    # ---------------- WHEN: add items and compute expected totals ----------------
    prices_by_name: dict[str, Decimal] = {}
    for name in PRODUCTS_TO_ADD:
        inventory.add_product_by_name(name)
        prices_by_name[name] = inventory.price_for_product(name)

    expected_item_total = money_sum(
        price for item_name, price in prices_by_name.items() if item_name != PRODUCT_TO_REMOVE
    )

    # ---------------- WHEN: remove an item and proceed to checkout ----------------
    inventory.go_to_cart()

    cart_page = CartPage(driver)
    cart_page.remove_item_by_name(PRODUCT_TO_REMOVE)
    cart_page.checkout()

    # ---------------- WHEN: enter checkout info ----------------
    data = load_json_test_data("tests/test_data/user_test_data.json")
    user_data = data["users"]["lion_roar"]
    user = CheckoutUser.from_dict(user_data, postal_code=random_postal_code_6_digits())

    info = CheckoutInfoPage(driver)
    info.fill_and_continue(user)

    # ---------------- THEN: assertions on overview ----------------
    overview = CheckoutOverviewPage(driver)

    actual_item_total = overview.item_total_value()
    assert approx_equal_money(
        actual_item_total, expected_item_total
    ), (
        "Item total mismatch. "
        f"expected={expected_item_total}, actual={actual_item_total}, "
        f"removed_item={PRODUCT_TO_REMOVE}"
    )

    tax = overview.tax_value()
    total = overview.total_value()

    assert actual_item_total > Decimal("0.00"), "Guard: item total must be > 0.00"

    tax_pct_truncated = int((tax / actual_item_total) * ONE_HUNDRED)
    assert tax_pct_truncated == EXPECTED_TAX_PCT_TRUNCATED, (
        "Tax percent truncated mismatch. "
        f"expected={EXPECTED_TAX_PCT_TRUNCATED}, actual={tax_pct_truncated}, "
        f"tax={tax}, item_total={actual_item_total}"
    )

    expected_total = actual_item_total + tax
    assert approx_equal_money(expected_total, total), (
        "Total mismatch. "
        f"expected={expected_total}, actual={total}, tax={tax}, item_total={actual_item_total}"
    )

    overview.finish()

    # ---------------- THEN: completion message ----------------
    complete = CheckoutCompletePage(driver)
    assert complete.confirmation_message() == EXPECTED_CONFIRMATION_MSG