import uuid
from contextvars import ContextVar
from typing import Optional, List, Any

# --- Constants ---
# Replaces the RequestAttributeConstants class
class RequestAttributeConstants:
    REQUEST_ID = "request_id"
    USER_ID = "user_id"
    REPORT_ROUTES = "report_routes"
    REPORT = "report"
    SAVE_RESPONSE = "save_response"
    SEND_REQUEST = "send_request"

# --- Context Variables ---
# These are the ContextVar instances that will hold our request-scoped state.
# They are the direct equivalent of your private static singleton instances.
REQUEST_ID_VAR: ContextVar[str] = ContextVar(RequestAttributeConstants.REQUEST_ID)
USER_ID_VAR: ContextVar[Optional[str]] = ContextVar(RequestAttributeConstants.USER_ID)
REPORT_ROUTES_VAR: ContextVar[List[str]] = ContextVar(RequestAttributeConstants.REPORT_ROUTES)
REPORT_VAR: ContextVar[bool] = ContextVar(RequestAttributeConstants.REPORT)
SAVE_RESPONSE_VAR: ContextVar[bool] = ContextVar(RequestAttributeConstants.SAVE_RESPONSE)
SEND_REQUEST_VAR: ContextVar[bool] = ContextVar(RequestAttributeConstants.SEND_REQUEST)

# --- Private Helpers ---

def _new_request_id() -> str:
    """Generates and sets a new request ID."""
    request_id = str(uuid.uuid4())
    REQUEST_ID_VAR.set(request_id)
    return request_id

# --- Getter Functions ---

def get_request_id() -> str:
    """
    Retrieves the request ID. If not set, a new one is generated,
    set in the context, and returned.
    """
    try:
        return REQUEST_ID_VAR.get()
    except LookupError:
        # Not set, so we create one.
        return _new_request_id()

def get_user_id() -> Optional[str]:
    """
    Retrieves the user ID from the context.
    Returns None if it was not set (e.g., by an auth middleware).
    """
    return USER_ID_VAR.get(None)

def get_report_routes() -> List[str]:
    """Retrieves report routes, defaulting to ['api/customer']."""
    return REPORT_ROUTES_VAR.get(['api/customer'])

def should_report() -> bool:
    """Checks if reporting is required, defaulting to False."""
    return REPORT_VAR.get(False)

def should_save_response() -> bool:
    """Checks if the response should be saved, defaulting to False."""
    return SAVE_RESPONSE_VAR.get(False)

def should_send_request() -> bool:
    """Checks if a request should be sent, defaulting to False."""
    return SEND_REQUEST_VAR.get(False)

# --- Setter Functions ---

def set_user_id(user_id: Optional[str]):
    """Sets the user ID in the context (typically called by auth middleware)."""
    USER_ID_VAR.set(user_id)

def set_report_routes(routes: Optional[List[str]] = None):
    """Sets the report routes in the context."""
    REPORT_ROUTES_VAR.set(routes if routes is not None else ['api/customer'])

def require_report(report: bool = True):
    """Sets the report flag in the context."""
    REPORT_VAR.set(report)

def require_save_response(save_response: bool = True):
    """Sets the save response flag in the context."""
    SAVE_RESPONSE_VAR.set(save_response)

def require_send_request(send_request: bool = True):
    """Sets the send request flag in the context."""
    SEND_REQUEST_VAR.set(send_request)