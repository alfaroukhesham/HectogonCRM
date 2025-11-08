import logging
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

from app.services.http_logger_service import HttpRequestLoggerService
from app.core.database import get_database

logger = logging.getLogger(__name__)


class LogHttpRequestsMiddleware(BaseHTTPMiddleware):
    """
    Middleware for logging HTTP requests and responses.
    Similar to Laravel's LogHttpRequests middleware.
    """
    
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        """
        Process the request and log it using the HTTP logger service.
        """
        try:
            # Get the database connection directly
            db = await get_database()
            
            # Skip logging if database is not available (e.g., in test environment)
            if db is None:
                logger.warning("Database not available, skipping HTTP logging")
                return await call_next(request)
            
            # Create the HTTP logger service
            http_logger_service = HttpRequestLoggerService(db)
            
            # Use the service's around method to wrap the request
            response = await http_logger_service.around(request, call_next)
            
            return response
            
        except Exception as e:
            logger.error(f"HTTP logging middleware error: {e}")
            # Continue with the request even if logging fails
            return await call_next(request)
