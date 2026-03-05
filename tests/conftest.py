from __future__ import annotations

import os
import pytest

from src.qa_automation.api.jsonplaceholder_client import JsonPlaceholderClient
from src.qa_automation.ui.driver_factory import create_chrome_driver
from src.qa_automation.framework.reporting.allure_helpers import (
    attach_text,
    attach_png,
    attach_html,
    attach_json,
)


# -------------------------
# CLI options (optional but useful)
# -------------------------
def pytest_addoption(parser) -> None:
    parser.addoption(
        "--headless",
        action="store_true",
        default=False,
        help="Run browser in headless mode",
    )


# -------------------------
# Base URL fixture
# -------------------------
@pytest.fixture(scope="session")
def base_ui_url() -> str:
    return "https://www.saucedemo.com/"


# -------------------------
# Selenium driver fixture
# -------------------------
@pytest.fixture
def driver(request):
    # Priority:
    # 1) pytest --headless
    # 2) env HEADLESS=true/false
    headless_cli = bool(request.config.getoption("--headless"))
    headless_env = os.getenv("HEADLESS", "false").lower() == "true"
    headless = headless_cli or headless_env

    driver = create_chrome_driver(headless=headless)
    yield driver
    driver.quit()


@pytest.fixture(scope="session")
def jsonplaceholder_base_url() -> str:
    return "https://jsonplaceholder.typicode.com"


@pytest.fixture
def jsonplaceholder_client(jsonplaceholder_base_url: str) -> JsonPlaceholderClient:
    return JsonPlaceholderClient(base_url=jsonplaceholder_base_url)

# -------------------------
# Allure attachments on failure
# -------------------------
def _attach_ui_artifacts(driver) -> None:
    try:
        attach_text("Current URL", driver.current_url)
    except Exception:
        pass

    try:
        attach_png("Screenshot", driver.get_screenshot_as_png())
    except Exception:
        pass

    try:
        attach_html("Page Source", driver.page_source)
    except Exception:
        pass


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    # Attach only if failed in the actual test body (not setup/teardown)
    if report.when != "call":
        return

    if report.failed:
        # UI: attach screenshot/html/url if driver fixture exists
        drv = item.funcargs.get("driver")
        if drv is not None:
            _attach_ui_artifacts(drv)

        # API: attach last response if available (optional)
        client = item.funcargs.get("jsonplaceholder_client")
        if client is not None and hasattr(client, "last_response"):
            try:
                attach_json("Last API Response", client.last_response)
            except Exception:
                pass