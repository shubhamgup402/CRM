from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse

from src.config import get_settings
from src.routers import stats, tickets
from src.utils.response import error_response


BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"


def _json_error(status_code: int, message: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content=error_response(message),
    )


def _static_page(filename: str) -> FileResponse | JSONResponse:
    file_path = STATIC_DIR / filename
    if not file_path.exists():
        return _json_error(
            status.HTTP_404_NOT_FOUND,
            f"Frontend file not found: {filename}",
        )

    return FileResponse(file_path)


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.allowed_origins),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(HTTPException)
    async def http_exception_handler(
        _request: Request,
        exc: HTTPException,
    ) -> JSONResponse:
        detail = exc.detail if isinstance(exc.detail, str) else "Request failed"
        return _json_error(exc.status_code, detail)

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        _request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        first_error: dict[str, Any] = exc.errors()[0] if exc.errors() else {}
        message = first_error.get("msg", "Invalid request")
        return _json_error(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            f"Invalid request: {message}",
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(
        _request: Request,
        _exc: Exception,
    ) -> JSONResponse:
        return _json_error(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            "Internal server error",
        )

    app.include_router(tickets.router, prefix=settings.api_prefix)
    app.include_router(stats.router, prefix=settings.api_prefix)

    @app.get("/", include_in_schema=False)
    def serve_index() -> FileResponse | JSONResponse:
        return _static_page("index.html")

    @app.get("/create", include_in_schema=False)
    def serve_create() -> FileResponse | JSONResponse:
        return _static_page("create.html")

    @app.get("/ticket", include_in_schema=False)
    def serve_ticket() -> FileResponse | JSONResponse:
        return _static_page("ticket.html")

    return app


app = create_app()

