from __future__ import annotations

from typing import Any

from fastapi import APIRouter, status
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from src.services import stats_service
from src.utils.response import error_response


router = APIRouter(prefix="/stats", tags=["stats"])


def _service_response(result: dict[str, Any]) -> JSONResponse:
    if result.get("success"):
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content=jsonable_encoder(result),
        )

    message = result.get("error") or "Stats could not be loaded"
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response(message),
    )


@router.get("")
def get_stats() -> JSONResponse:
    result = stats_service.get_dashboard_stats()
    return _service_response(result)

