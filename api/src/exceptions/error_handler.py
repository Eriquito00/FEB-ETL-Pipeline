import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.exceptions.exceptions import AppException

logger = logging.getLogger(__name__)

async def app_exception_handler(
    request: Request,
    exc: AppException
):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status_code": exc.status_code,
            "detail": exc.message,
            "path": request.url.path
        }
    )


async def unexpected_exception_handler(
    request: Request,
    exc: Exception
):
    logger.error(
        "Unexpected error",
        exc_info=exc
    )

    return JSONResponse(
        status_code=500,
        content={
            "status_code": 500,
            "detail": "Internal server error",
            "path": request.url.path
        }
    )


def register_exception_handlers(app: FastAPI):
    app.add_exception_handler(
        AppException,
        app_exception_handler
    )

    app.add_exception_handler(
        Exception,
        unexpected_exception_handler
    )