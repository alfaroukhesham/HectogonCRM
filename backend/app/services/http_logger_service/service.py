import json
import logging
import traceback
from typing import Dict, Any, Optional, List
from fastapi import Request, Response
from fastapi.responses import StreamingResponse, FileResponse
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId

from app.models.http_request_log import HttpRequestLog
from app.core.constants.request_context import (
    get_request_id, 
    get_user_id, 
    get_report_routes, 
    should_save_response,
    require_report
)
from app.core.config import settings

logger = logging.getLogger(__name__)


class HttpRequestLoggerService:
    """Service for logging HTTP requests and responses to MongoDB."""
    
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
        self.collection = db.http_request_logs
    
    async def around(self, request: Request, call_next) -> Response:
        """
        Wrap request handling to log request/response data.
        Similar to Laravel's around() method.
        """
        # Set save_response flag based on config
        from app.core.constants.request_context import require_save_response
        require_save_response(settings.HTTP_LOG_RESPONSE)
        
        start_time = self._get_current_time_ms()
        
        try:
            response = await call_next(request)
        except Exception as e:
            logger.error(f"Request processing error: {e}")
            # Create error response using api_response
            from app.core.api_response import error
            from app.core.constants.http_code import ServerErrors
            response = error(
                status_code=ServerErrors.INTERNAL_SERVER_ERROR,
                message_args={"error": str(e)}
            )
        
        # Skip logging for streaming/file responses
        if isinstance(response, (StreamingResponse, FileResponse)):
            return response
        
        if not response:
            from app.core.api_response import error
            from app.core.constants.http_code import ServerErrors
            response = error(
                status_code=ServerErrors.INTERNAL_SERVER_ERROR,
                message_args={"error": "No response."}
            )
        
        # Calculate response time
        time_ms = self._get_current_time_ms() - start_time
        
        # Log the request/response
        await self.log(request, response, time_ms)
        
        return response
    
    async def log(self, request: Request, response: Response, time_ms: float) -> None:
        """
        Log request and response data to MongoDB.
        Similar to Laravel's log() method.
        """
        try:
            request_id = get_request_id()
            path = request.url.path
            
            # Check if this is a report route
            report_routes = get_report_routes()
            for report_route in report_routes:
                if report_route in path:
                    require_report(True)
                    break
            
            # Get request data (redacted)
            request_data = await self._get_request_data(request)
            request_data = self.redact(request_data)
            
            # Get response data if enabled
            response_data = None
            if should_save_response():
                response_data = await self._get_response_data(response)
            
            # Get debug backtrace if not in production
            debug_backtrace = None
            if not settings.LOG_LEVEL == "INFO":  # Not production
                debug_backtrace = traceback.format_stack()
            
            # Create log entry
            log_entry = HttpRequestLog(
                id=request_id,
                user_id=get_user_id(),
                route=request.url.path,
                proxy_host=request.headers.get("X-Forwarded-For"),
                debug_backtrace=debug_backtrace,
                type=request.method,
                code=response.status_code,
                target=str(request.url),
                time_ms=time_ms,
                data=request_data,
                response=response_data,
                ip_address=request.client.host if request.client else None
            )
            
            # Insert into database
            await self.collection.insert_one(log_entry.dict_for_db())
            
        except Exception as e:
            logger.error(f"Failed to log HTTP request: {e}")
    
    async def _get_request_data(self, request: Request) -> Dict[str, Any]:
        """Extract request data from FastAPI request."""
        try:
            # Get query parameters
            query_params = dict(request.query_params)
            
            # Get form data
            form_data = {}
            if request.headers.get("content-type", "").startswith("application/x-www-form-urlencoded"):
                try:
                    form = await request.form()
                    form_data = dict(form)
                except Exception:
                    pass
            
            # Get JSON body
            json_data = {}
            if request.headers.get("content-type", "").startswith("application/json"):
                try:
                    body = await request.body()
                    if body:
                        json_data = json.loads(body)
                except Exception:
                    pass
            
            return {
                "query_params": query_params,
                "form_data": form_data,
                "json_data": json_data,
                "headers": dict(request.headers)
            }
        except Exception as e:
            logger.error(f"Failed to extract request data: {e}")
            return {}
    
    async def _get_response_data(self, response: Response) -> Optional[Dict[str, Any]]:
        """Extract response data from FastAPI response."""
        try:
            if hasattr(response, 'body') and response.body:
                content = response.body
                if isinstance(content, bytes):
                    content = content.decode('utf-8')
                
                # Try to parse as JSON
                try:
                    return json.loads(content)
                except json.JSONDecodeError:
                    # Return as string if not JSON
                    return {"content": content}
            return None
        except Exception as e:
            logger.error(f"Failed to extract response data: {e}")
            return None
    
    def redact(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Redact sensitive fields from data.
        Similar to Laravel's redact() method.
        """
        sensitive_keys = [
            'password', 'password_confirmation', 'token', 
            'authorization', 'auth', 'secret', 'api_key'
        ]
        
        def redact_recursive(obj):
            if isinstance(obj, dict):
                return {k: '***' if k.lower() in sensitive_keys else redact_recursive(v) 
                       for k, v in obj.items()}
            elif isinstance(obj, list):
                return [redact_recursive(item) for item in obj]
            else:
                return obj
        
        return redact_recursive(data)
    
    async def cleanup_old_logs(self) -> int:
        """
        Delete logs older than retention period.
        Returns number of deleted documents.
        """
        try:
            from datetime import datetime, timezone, timedelta
            
            cutoff_date = datetime.now(timezone.utc) - timedelta(days=settings.HTTP_LOG_RETENTION_DAYS)
            
            result = await self.collection.delete_many({
                "created_at": {"$lt": cutoff_date}
            })
            
            logger.info(f"Cleaned up {result.deleted_count} old HTTP request logs")
            return result.deleted_count
            
        except Exception as e:
            logger.error(f"Failed to cleanup old logs: {e}")
            return 0
    
    def _get_current_time_ms(self) -> float:
        """Get current time in milliseconds."""
        import time
        return time.time() * 1000

