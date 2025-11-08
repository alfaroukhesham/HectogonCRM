from datetime import datetime, timezone
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field
from bson import ObjectId
import uuid


class HttpRequestLog(BaseModel):
    """Model for logging HTTP requests and responses."""
    
    id: Optional[str] = Field(None, alias="_id")
    uuid: str = Field(default_factory=lambda: str(uuid.uuid4()))
    direction: str = Field(default="IN")
    user_id: Optional[str] = None
    route: Optional[str] = None
    proxy_host: Optional[str] = None
    debug_backtrace: Optional[List[Dict[str, Any]]] = None
    type: str = Field(..., description="HTTP method")
    category: str = Field(default="INCOMING_REQUEST")
    code: int = Field(..., description="HTTP status code")
    target: str = Field(..., description="Full URL")
    time_ms: float = Field(..., description="Response time in milliseconds")
    data: Dict[str, Any] = Field(default_factory=dict, description="Request payload")
    response: Optional[Dict[str, Any]] = None
    ip_address: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {
            ObjectId: str,
            datetime: lambda v: v.isoformat()
        }

    def dict_for_db(self) -> Dict[str, Any]:
        """Convert to dictionary suitable for MongoDB storage."""
        data = self.dict(by_alias=True, exclude_none=True)
        if self.id:
            data["_id"] = ObjectId(self.id)
        return data

