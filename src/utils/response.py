from __future__ import annotations

from typing import Any


def api_response(success: bool, data: Any = None, error: str | None = None) -> dict[str, Any]:
    return {
        "success": success,
        "data": data,
        "error": error,
    }


def success_response(data: Any = None) -> dict[str, Any]:
    return api_response(success=True, data=data, error=None)


def error_response(error: str) -> dict[str, Any]:
    return api_response(success=False, data=None, error=error)

