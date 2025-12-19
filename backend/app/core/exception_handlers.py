"""
Global exception handlers for the API.

This module provides exception handlers that convert all exceptions
to the standardized ApiResponse envelope format.
"""
import logging
from typing import Union
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from pydantic import ValidationError

from app.core.responses import (
    create_error_dict,
    format_validation_errors,
    create_response_meta
)


logger = logging.getLogger(__name__)


async def http_exception_handler(
    request: Request, 
    exc: StarletteHTTPException
) -> JSONResponse:
    """
    Handle HTTP exceptions and return envelope format.
    
    Args:
        request: FastAPI request
        exc: HTTP exception
        
    Returns:
        JSONResponse with error envelope
    """
    meta = create_response_meta(request)
    
    # Extract error details from exception
    detail = exc.detail
    errors = None
    message = "An error occurred"
    
    if isinstance(detail, str):
        message = detail
    elif isinstance(detail, dict):
        message = detail.get("message", detail.get("detail", str(detail)))
        if "errors" in detail:
            errors = detail["errors"]
    elif isinstance(detail, list):
        # Validation-like errors
        errors = [{"message": str(e)} for e in detail]
        message = "Validation failed"
    else:
        message = str(detail) if detail else "An error occurred"
    
    # Create error detail if not already provided
    if errors is None:
        errors = [{"message": message, "type": "http_error", "code": f"HTTP_{exc.status_code}"}]
    
    content = {
        "success": False,
        "data": None,
        "message": message,
        "errors": errors,
        "meta": meta.model_dump()
    }
    
    return JSONResponse(
        status_code=exc.status_code,
        content=content,
        headers=getattr(exc, "headers", None)
    )


async def validation_exception_handler(
    request: Request, 
    exc: RequestValidationError
) -> JSONResponse:
    """
    Handle Pydantic validation errors and return envelope format.
    
    Args:
        request: FastAPI request
        exc: Validation exception
        
    Returns:
        JSONResponse with error envelope
    """
    meta = create_response_meta(request)
    
    # Format validation errors
    errors = format_validation_errors(exc.errors())
    
    content = {
        "success": False,
        "data": None,
        "message": "Validation failed",
        "errors": errors,
        "meta": meta.model_dump()
    }
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=content
    )


async def pydantic_validation_exception_handler(
    request: Request, 
    exc: ValidationError
) -> JSONResponse:
    """
    Handle Pydantic ValidationError (not RequestValidationError) and return envelope format.
    
    Args:
        request: FastAPI request
        exc: Pydantic ValidationError
        
    Returns:
        JSONResponse with error envelope
    """
    meta = create_response_meta(request)
    
    # Format validation errors
    errors = format_validation_errors(exc.errors())
    
    content = {
        "success": False,
        "data": None,
        "message": "Validation failed",
        "errors": errors,
        "meta": meta.model_dump()
    }
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=content
    )


async def generic_exception_handler(
    request: Request, 
    exc: Exception
) -> JSONResponse:
    """
    Handle all unhandled exceptions and return envelope format.
    
    Args:
        request: FastAPI request
        exc: Generic exception
        
    Returns:
        JSONResponse with error envelope
    """
    # Log the full exception for debugging
    logger.error(
        f"Unhandled exception: {type(exc).__name__}: {str(exc)}",
        exc_info=True,
        extra={
            "path": request.url.path,
            "method": request.method,
        }
    )
    
    meta = create_response_meta(request)
    
    content = {
        "success": False,
        "data": None,
        "message": "An internal server error occurred",
        "errors": [{
            "message": "Internal server error",
            "type": "server_error",
            "code": "INTERNAL_ERROR"
        }],
        "meta": meta.model_dump()
    }
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=content
    )


def register_exception_handlers(app: FastAPI) -> None:
    """
    Register all exception handlers with the FastAPI application.
    
    Args:
        app: FastAPI application instance
    """
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(ValidationError, pydantic_validation_exception_handler)
    app.add_exception_handler(Exception, generic_exception_handler)


