from __future__ import annotations

from dataclasses import dataclass
from typing import Any
import requests


@dataclass
class HttpResponse:
    status_code: int
    json: dict[str, Any]


class HttpClient:
    def __init__(self, base_url: str, timeout_s: int = 15) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout_s = timeout_s
        self.session = requests.Session()

    def request(self, method: str, path: str, json: dict[str, Any] | None = None) -> HttpResponse:
        url = f"{self.base_url}/{path.lstrip('/')}"
        resp = self.session.request(method=method, url=url, json=json, timeout=self.timeout_s)
        data = resp.json() if resp.content else {}
        return HttpResponse(status_code=resp.status_code, json=data)