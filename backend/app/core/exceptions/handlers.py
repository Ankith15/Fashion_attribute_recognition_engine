from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from exceptions.base import BaseAppException
import logging
# import asyncio

# Enterprice level Logging setup
# In a real app, this would push logs to DAtadog, sentry or cloudwatch

logger = logging.getLogger("FARE.error_handler")

async def  app_exception_handler(request: Request, exc: BaseAppException):
    """
    Catches our custom, predictable business errors."""
    logger.error(
        f"Business Error: {exc.error_code} | Path: {request.url.path} | Msg: {exc.message}"
    )
    return JSONResponse(
        status_code = exc.status_code,
        content = {
            "error":True,
            "code": exc.error_code,
            "message":exc.message,
            "details":exc.details,
            "path":request.url.path
        }
    )

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Catches fastapi/Pydantic valication errors (e.g., missing 'file' field).
    """
    error_details = exc.errors()
    logger.warning(f"Validation Failed: {request.url.path} | {error_details}")
    return JSONResponse(
        status_code = status.HTTP_422_UNPROCESSABLE_ENTITY,
        content = {
            "error":True,
            "code": "VALIDATION_ERROR",
            "message": "Input validation failed",
            "details": error_details,
            "path": request.url.path
        }
    )

async def unhandled_exception_handler(request: Request, exc:Exception):
    """
    The Safety net  catches 500 internal server errors (crashes).
    critical: Never show the stack trace to the user in production."""

    # log the full stack trace for developers

    logger.critical(f"CRITICAL CRASH: {request.url.path}",exc_info=True)

    return JSONResponse(
        status_code = status.HTTP_500_INTERNAL_SERVER_ERROR,
        content = {
            "error": True,
            "Code": "INTERNAL_SERVER_ERROR",
            "message": "An unexpected error occurred. Our team has been notified. ",
            "path": request.url.path
        }
    )