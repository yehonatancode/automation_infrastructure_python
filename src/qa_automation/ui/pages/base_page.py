from __future__ import annotations

from selenium.webdriver.remote.webdriver import WebDriver, WebElement
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException


class BasePage:
    def __init__(self, driver: WebDriver, timeout_s: int = 10) -> None:
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout_s)

    def open(self, url: str) -> None:
        try:
            self.driver.get(url)
        except Exception as e:
            raise AssertionError(f"Failed to open URL: {url}. Error: {e}") from e

    def find(self, by: By, value: str) -> WebElement:
        try:
            return self.wait.until(EC.presence_of_element_located((by, value)))
        except TimeoutException as e:
            raise AssertionError(f"Timed out finding element: {by}={value}") from e

    def find_all(self, by: By, value: str) -> list[WebElement]:
        try:
            self.wait.until(EC.presence_of_element_located((by, value)))
            return self.driver.find_elements(by, value)
        except TimeoutException as e:
            raise AssertionError(f"Timed out finding elements: {by}={value}") from e

    def click(self, by: By, value: str) -> None:
        try:
            # Get element first (presence), scroll into view, then click when clickable
            el = self.wait.until(EC.presence_of_element_located((by, value)))
            self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)

            el = self.wait.until(EC.element_to_be_clickable((by, value)))
            el.click()
        except TimeoutException as e:
            raise AssertionError(f"Timed out clicking: {by}={value}") from e
        except Exception as e:
            raise AssertionError(f"Failed clicking: {by}={value}. Error: {e}") from e

    def type(self, by: By, value: str, text: str) -> None:
        try:
            el = self.wait.until(EC.visibility_of_element_located((by, value)))
            el.clear()
            el.send_keys(text)
        except TimeoutException as e:
            raise AssertionError(f"Timed out typing into element: {by}={value}") from e
        except Exception as e:
            raise AssertionError(f"Failed typing into: {by}={value}. Error: {e}") from e

    def text_of(self, by: By, value: str) -> str:
        try:
            el = self.wait.until(EC.visibility_of_element_located((by, value)))
            return el.text.strip()
        except TimeoutException as e:
            raise AssertionError(f"Timed out reading text from: {by}={value}") from e
        except Exception as e:
            raise AssertionError(f"Failed reading text from: {by}={value}. Error: {e}") from e