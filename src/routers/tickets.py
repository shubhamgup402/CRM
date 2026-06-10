from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Query, status
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from src.models.ticket import TicketCreate, TicketPriority, TicketStatus, TicketUpdate
from src.services import ticket_service
from src.utils.response import error_response


router = APIRouter(prefix="/tickets", tags=["tickets"])


def _error_status_code(message: str) -> int:
    normalized_message = message.lower()

    if "not found" in normalized_message:
        return status.HTTP_404_NOT_FOUND

    if (
        "missing" in normalized_message
        or "required" in normalized_message
        or "provided" in normalized_message
        or "invalid" in normalized_message
    ):
        return status.HTTP_400_BAD_REQUEST

    return status.HTTP_500_INTERNAL_SERVER_ERROR


def _service_response(result: dict[str, Any], success_status_code: int) -> JSONResponse:
    if result.get("success"):
        return JSONResponse(
            status_code=success_status_code,
            content=jsonable_encoder(result),
        )

    message = result.get("error") or "Request could not be completed"
    return JSONResponse(
        status_code=_error_status_code(message),
        content=error_response(message),
    )


@router.post("", status_code=status.HTTP_201_CREATED)
def create_ticket(ticket: TicketCreate) -> JSONResponse:
    result = ticket_service.create_ticket(ticket)
    return _service_response(result, status.HTTP_201_CREATED)


@router.get("")
def list_tickets(
    status_filter: TicketStatus | None = Query(default=None, alias="status"),
    priority: TicketPriority | None = None,
    search: str | None = None,
) -> JSONResponse:
    result = ticket_service.list_tickets(
        status=status_filter,
        priority=priority,
        search=search,
    )
    return _service_response(result, status.HTTP_200_OK)


@router.get("/{ticket_id}")
def get_ticket(ticket_id: str) -> JSONResponse:
    result = ticket_service.get_ticket(ticket_id)
    return _service_response(result, status.HTTP_200_OK)


@router.put("/{ticket_id}")
def update_ticket(ticket_id: str, ticket: TicketUpdate) -> JSONResponse:
    result = ticket_service.update_ticket(ticket_id, ticket)
    return _service_response(result, status.HTTP_200_OK)

