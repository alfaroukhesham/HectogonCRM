import logging
from fastapi import Request, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.api_response import (
    validation_error,
    unauthorized,
    not_found,
    forbidden,
    error
)
from app.core.constants.http_code import ServerErrors

logger = logging.getLogger(__name__)


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """
    Handle validation errors (422 Unprocessable Entity).
    Similar to Laravel's ValidationException handling.
    """
    logger.warning(f"Validation error: {exc.errors()}")
    
    return validation_error(
        data=exc.errors(),
        message_args={"error": "Validation failed"}
    )


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """
    Handle HTTP exceptions with status-specific responses.
    Similar to Laravel's HttpException handling.
    """
    logger.warning(f"HTTP exception: {exc.status_code} - {exc.detail}")
    
    if exc.status_code == 401:
        return unauthorized(
            message_args={"error": "Unauthenticated."}
        )
    elif exc.status_code == 403:
        return forbidden(
            message_args={"error": str(exc.detail)}
        )
    elif exc.status_code == 404:
        return not_found(
            message_args={"error": "The requested resource was not found."}
        )
    else:
        return error(
            status_code=exc.status_code,
            message_args={"error": str(exc.detail)}
        )


async def starlette_http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    """
    Handle Starlette HTTP exceptions.
    """
    logger.warning(f"Starlette HTTP exception: {exc.status_code} - {exc.detail}")
    
    if exc.status_code == 401:
        return unauthorized(
            message_args={"error": "Unauthenticated."}
        )
    elif exc.status_code == 403:
        return forbidden(
            message_args={"error": str(exc.detail)}
        )
    elif exc.status_code == 404:
        return not_found(
            message_args={"error": "The requested resource was not found."}
        )
    else:
        return error(
            status_code=exc.status_code,
            message_args={"error": str(exc.detail)}
        )


async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Handle all other unhandled exceptions.
    Similar to Laravel's default exception handling.
    """
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    
    # Check if we're in debug mode (similar to Laravel's config('app.debug'))
    from app.core.config import settings
    debug_mode = settings.LOG_LEVEL != "INFO"  # Not production
    
    error_message = str(exc) if debug_mode else "A server error occurred."
    
    return error(
        status_code=ServerErrors.INTERNAL_SERVER_ERROR,
        message_args={"error": error_message}
    )

