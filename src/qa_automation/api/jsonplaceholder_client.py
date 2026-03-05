from dataclasses import dataclass
from typing import Any, Optional
import requests


@dataclass
class HttpResponse:
    status_code: int
    json: dict[str, Any]
    text: str


class JsonPlaceholderClient:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")
        self.last_response: Optional[dict[str, Any]] = None

    def _wrap(self, r: requests.Response) -> HttpResponse:
        try:
            j = r.json()
        except Exception:
            j = {}
        resp = HttpResponse(status_code=r.status_code, json=j, text=r.text)

        # Store a clean snapshot for Allure attachments
        self.last_response = {
            "url": r.url,
            "status_code": r.status_code,
            "json": j,
            "text": r.text[:2000],  # avoid huge logs
        }
        return resp

    def create_post(self, payload: dict[str, Any]) -> HttpResponse:
        r = requests.post(f"{self.base_url}/posts", json=payload, timeout=10)
        return self._wrap(r)

    def get_post(self, post_id: int) -> HttpResponse:
        r = requests.get(f"{self.base_url}/posts/{post_id}", timeout=10)
        return self._wrap(r)

    def patch_post(self, post_id: int, payload: dict[str, Any]) -> HttpResponse:
        r = requests.patch(f"{self.base_url}/posts/{post_id}", json=payload, timeout=10)
        return self._wrap(r)

    def delete_post(self, post_id: int) -> HttpResponse:
        r = requests.delete(f"{self.base_url}/posts/{post_id}", timeout=10)
        return self._wrap(r)