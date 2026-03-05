import json
from typing import Any, Optional

import allure


def attach_text(name: str, text: str) -> None:
    allure.attach(text, name=name, attachment_type=allure.attachment_type.TEXT)


def attach_json(name: str, payload: Any) -> None:
    try:
        pretty = json.dumps(payload, indent=2, ensure_ascii=False)
    except Exception:
        pretty = str(payload)
    allure.attach(pretty, name=name, attachment_type=allure.attachment_type.JSON)


def attach_png(name: str, png_bytes: bytes) -> None:
    allure.attach(png_bytes, name=name, attachment_type=allure.attachment_type.PNG)


def attach_html(name: str, html: str) -> None:
    allure.attach(html, name=name, attachment_type=allure.attachment_type.HTML)


def safe_attach_exception(name: str, exc: BaseException) -> None:
    attach_text(name, f"{type(exc).__name__}: {exc}")