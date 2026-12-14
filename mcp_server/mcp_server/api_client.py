"""Thin HTTP client for FastAPI. Tools never open Postgres directly."""

from __future__ import annotations

from typing import Any

import httpx

from mcp_server.config import get_settings


class ApiError(RuntimeError):
    """Raised when the API returns an error or is unreachable."""

    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


def api_request(
    method: str,
    path: str,
    *,
    json: Any | None = None,
    params: dict[str, Any] | None = None,
) -> Any:
    settings = get_settings()
    url = f"{settings.api_base_url.rstrip('/')}{path}"
    try:
        with httpx.Client(timeout=30.0) as client:
            response = client.request(method, url, json=json, params=params)
    except httpx.HTTPError as exc:
        raise ApiError(f"API unreachable ({method} {path}): {exc}") from exc

    if response.status_code >= 400:
        detail: str
        try:
            body = response.json()
            detail = str(body.get("detail", body))
        except Exception:
            detail = response.text or response.reason_phrase
        raise ApiError(
            f"API {method} {path} → {response.status_code}: {detail}",
            status_code=response.status_code,
        )

    if response.status_code == 204 or not response.content:
        return None
    return response.json()
