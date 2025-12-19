"""
API Response envelope model for standardized API responses.

This module provides generic response models for wrapping all API responses
in a consistent envelope format with success status, data, messages, errors, and metadata.
"""
from datetime import datetime, timezone
from typing import Any, Generic, List, Optional, TypeVar
from pydantic import BaseModel, Field
from pydantic.generics import GenericModel


# Type variable for generic data
T = TypeVar("T")


class ResponseMeta(BaseModel):
    """Metadata for API responses."""
    timestamp: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(),
        description="ISO 8601 timestamp of the response"
    )
    version: str = Field(default="v1", description="API version")
    request_id: Optional[str] = Field(
        default=None, 
        description="Unique request identifier for tracing"
    )


class ErrorDetail(BaseModel):
    """Detailed error information."""
    code: Optional[str] = Field(default=None, description="Error code")
    field: Optional[str] = Field(default=None, description="Field that caused the error")
    message: str = Field(..., description="Error message")
    type: Optional[str] = Field(default=None, description="Error type")


class ApiResponse(GenericModel, Generic[T]):
    """
    Generic API response envelope.
    
    All API responses are wrapped in this envelope for consistency.
    
    Attributes:
        success: Whether the request was successful
        data: The actual response data (generic type)
        message: Optional human-readable message
        errors: Optional list of error details
        meta: Response metadata including timestamp and version
    """
    success: bool = Field(..., description="Whether the request was successful")
    data: Optional[T] = Field(default=None, description="Response data")
    message: Optional[str] = Field(default=None, description="Human-readable message")
    errors: Optional[List[ErrorDetail]] = Field(
        default=None, 
        description="List of error details for failed requests"
    )
    meta: ResponseMeta = Field(
        default_factory=ResponseMeta,
        description="Response metadata"
    )

    class Config:
        """Pydantic configuration."""
        json_schema_extra = {
            "example": {
                "success": True,
                "data": {"id": "123", "name": "Example"},
                "message": "Resource retrieved successfully",
                "errors": None,
                "meta": {
                    "timestamp": "2025-12-18T12:00:00Z",
                    "version": "v1",
                    "request_id": "req_abc123"
                }
            }
        }


class PaginatedData(GenericModel, Generic[T]):
    """Wrapper for paginated data responses."""
    items: List[T] = Field(..., description="List of items")
    total: int = Field(..., description="Total number of items")
    page: int = Field(default=1, description="Current page number")
    page_size: int = Field(default=20, description="Number of items per page")
    total_pages: int = Field(..., description="Total number of pages")


class ApiResponsePaginated(GenericModel, Generic[T]):
    """
    Generic paginated API response envelope.
    
    Used for endpoints that return paginated lists.
    """
    success: bool = Field(..., description="Whether the request was successful")
    data: Optional[PaginatedData[T]] = Field(default=None, description="Paginated response data")
    message: Optional[str] = Field(default=None, description="Human-readable message")
    errors: Optional[List[ErrorDetail]] = Field(
        default=None, 
        description="List of error details for failed requests"
    )
    meta: ResponseMeta = Field(
        default_factory=ResponseMeta,
        description="Response metadata"
    )


# Type aliases for common response types
SuccessResponse = ApiResponse[dict]
ErrorResponse = ApiResponse[None]
ListResponse = ApiResponse[List[Any]]


