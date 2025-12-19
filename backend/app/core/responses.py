"""
Response utility functions for creating standardized API responses.

This module provides helper functions to wrap data in the ApiResponse envelope format.
"""
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, TypeVar, Union
from fastapi import Request
from fastapi.responses import JSONResponse

from app.models.api_response import (
    ApiResponse,
    ResponseMeta,
    ErrorDetail,
    PaginatedData,
    ApiResponsePaginated
)
from app.core.config import settings


T = TypeVar("T")


def get_request_id(request: Optional[Request] = None) -> Optional[str]:
    """
    Extract request ID from request headers.
    
    Args:
        request: FastAPI request object
        
    Returns:
        Request ID if present in headers, None otherwise
    """
    if request is None:
        return None
    
    # Check common request ID headers
    for header in ["X-Request-ID", "X-Correlation-ID", "Request-ID"]:
        request_id = request.headers.get(header)
        if request_id:
            return request_id
    
    return None


def create_response_meta(request: Optional[Request] = None) -> ResponseMeta:
    """
    Create response metadata.
    
    Args:
        request: Optional FastAPI request object for extracting request ID
        
    Returns:
        ResponseMeta object with timestamp, version, and request ID
    """
    return ResponseMeta(
        timestamp=datetime.now(timezone.utc).isoformat(),
        version=settings.API_VERSION,
        request_id=get_request_id(request)
    )


def create_success_response(
    data: Any,
    message: Optional[str] = None,
    request: Optional[Request] = None
) -> Dict[str, Any]:
    """
    Create a success response envelope.
    
    Args:
        data: The response data to wrap
        message: Optional success message
        request: Optional FastAPI request for metadata
        
    Returns:
        Dictionary representing the ApiResponse envelope
    """
    meta = create_response_meta(request)
    
    return {
        "success": True,
        "data": data,
        "message": message,
        "errors": None,
        "meta": meta.model_dump()
    }


def create_error_response(
    message: str,
    errors: Optional[List[Union[ErrorDetail, Dict[str, Any]]]] = None,
    status_code: int = 400,
    request: Optional[Request] = None
) -> JSONResponse:
    """
    Create an error response envelope as a JSONResponse.
    
    Args:
        message: Error message
        errors: Optional list of error details
        status_code: HTTP status code
        request: Optional FastAPI request for metadata
        
    Returns:
        JSONResponse with error envelope
    """
    meta = create_response_meta(request)
    
    # Convert ErrorDetail objects to dicts if needed
    error_list = None
    if errors:
        error_list = []
        for error in errors:
            if isinstance(error, ErrorDetail):
                error_list.append(error.model_dump())
            elif isinstance(error, dict):
                error_list.append(error)
            else:
                error_list.append({"message": str(error)})
    
    content = {
        "success": False,
        "data": None,
        "message": message,
        "errors": error_list,
        "meta": meta.model_dump()
    }
    
    return JSONResponse(status_code=status_code, content=content)


def create_error_dict(
    message: str,
    errors: Optional[List[Union[ErrorDetail, Dict[str, Any]]]] = None,
    request: Optional[Request] = None
) -> Dict[str, Any]:
    """
    Create an error response envelope as a dictionary.
    
    Args:
        message: Error message
        errors: Optional list of error details
        request: Optional FastAPI request for metadata
        
    Returns:
        Dictionary representing the error envelope
    """
    meta = create_response_meta(request)
    
    # Convert ErrorDetail objects to dicts if needed
    error_list = None
    if errors:
        error_list = []
        for error in errors:
            if isinstance(error, ErrorDetail):
                error_list.append(error.model_dump())
            elif isinstance(error, dict):
                error_list.append(error)
            else:
                error_list.append({"message": str(error)})
    
    return {
        "success": False,
        "data": None,
        "message": message,
        "errors": error_list,
        "meta": meta.model_dump()
    }


def create_paginated_response(
    items: List[Any],
    total: int,
    page: int = 1,
    page_size: int = 20,
    message: Optional[str] = None,
    request: Optional[Request] = None
) -> Dict[str, Any]:
    """
    Create a paginated success response envelope.
    
    Args:
        items: List of items for current page
        total: Total number of items
        page: Current page number
        page_size: Number of items per page
        message: Optional success message
        request: Optional FastAPI request for metadata
        
    Returns:
        Dictionary representing the paginated ApiResponse envelope
    """
    total_pages = (total + page_size - 1) // page_size if page_size > 0 else 0
    meta = create_response_meta(request)
    
    return {
        "success": True,
        "data": {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages
        },
        "message": message,
        "errors": None,
        "meta": meta.model_dump()
    }


def format_validation_errors(errors: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Format Pydantic validation errors into ErrorDetail format.
    
    Args:
        errors: List of Pydantic validation errors
        
    Returns:
        List of formatted error details
    """
    formatted = []
    for error in errors:
        loc = error.get("loc", [])
        field = ".".join(str(l) for l in loc) if loc else None
        
        formatted.append({
            "code": error.get("type", "validation_error"),
            "field": field,
            "message": error.get("msg", "Validation error"),
            "type": "validation_error"
        })
    
    return formatted


