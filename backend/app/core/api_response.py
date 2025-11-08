from fastapi.responses import JSONResponse
from typing import Any, Dict, Optional
from .constants.http_code import Success, ClientErrors, MESSAGES
from .constants.request_context import get_request_id


def success(
    data: Any = None,
    status_code: int = Success.OK,
    headers: Optional[Dict[str, str]] = None,
    override_keys: Optional[Dict[str, Any]] = None
) -> JSONResponse:
    """
    Generates a standard success JSON response.
    """
    response_data = {
        # Use the getter from the centralized request_context
        "request_id": get_request_id(),
        "status": True,
        "message": MESSAGES.get(status_code, "OK"),
        "data": data if data is not None else [],
    }

    if override_keys:
        response_data.update(override_keys)

    return JSONResponse(
        content=response_data,
        status_code=status_code,
        headers=headers
    )

def error(
    status_code: int,
    data: Any = None,
    message_args: Optional[Dict[str, str]] = None,
    headers: Optional[Dict[str, str]] = None,
    extra_keys: Optional[Dict[str, Any]] = None
) -> JSONResponse:
    """
    Generates a standard error JSON response.
    """
    if message_args is None:
        message_args = {"error": "ERR"}

    # Get the message template and format it
    message_template = MESSAGES.get(status_code, "An unknown error occurred.")
    try:
        message = message_template.format(**message_args)
    except KeyError:
        # Fallback if message_args doesn't match template
        message = message_template.replace("{error}", message_args.get("error", "ERR"))

    payload = {
        # Use the getter from the centralized request_context
        "request_id": get_request_id(),
        "status": False,
        "message": message,
        "data": data if data is not None else [],
    }

    if extra_keys:
        payload.update(extra_keys)

    return JSONResponse(
        content=payload,
        status_code=status_code,
        headers=headers
    )

# --- Success Helpers ---
# (No changes needed in the helpers below)

def ok(data: Any = None, headers: Optional[Dict[str, str]] = None) -> JSONResponse:
    return success(data, Success.OK, headers)

def created(data: Any = None, headers: Optional[Dict[str, str]] = None) -> JSONResponse:
    return success(data, Success.CREATED, headers)

def accepted(data: Any = None, headers: Optional[Dict[str, str]] = None) -> JSONResponse:
    return success(data, Success.ACCEPTED, headers)

def no_content(data: Any = None, headers: Optional[Dict[str, str]] = None) -> JSONResponse:
    return success(data, Success.NO_CONTENT, headers)

# (Add other success helpers like reset_content, partial_content, etc. as needed)


# --- Error Helpers ---
# (No changes needed in the helpers below)

def validation_error(
    data: Any = None,
    message_args: Optional[Dict[str, str]] = None,
    headers: Optional[Dict[str, str]] = None,
    extra_keys: Optional[Dict[str, Any]] = None
) -> JSONResponse:
    return error(ClientErrors.UNPROCESSABLE_ENTITY, data, message_args, headers, extra_keys)

def bad_request(
    data: Any = None,
    message_args: Optional[Dict[str, str]] = None,
    headers: Optional[Dict[str, str]] = None,
    extra_keys: Optional[Dict[str, Any]] = None
) -> JSONResponse:
    return error(ClientErrors.BAD_REQUEST, data, message_args, headers, extra_keys)

def unauthorized(
    data: Any = None,
    message_args: Optional[Dict[str, str]] = None,
    headers: Optional[Dict[str, str]] = None,
    extra_keys: Optional[Dict[str, Any]] = None
) -> JSONResponse:
    return error(ClientErrors.UNAUTHORIZED, data, message_args, headers, extra_keys)

def forbidden(
    data: Any = None,
    message_args: Optional[Dict[str, str]] = None,
    headers: Optional[Dict[str, str]] = None,
    extra_keys: Optional[Dict[str, Any]] = None
) -> JSONResponse:
    return error(ClientErrors.FORBIDDEN, data, message_args, headers, extra_keys)

def not_found(
    data: Any = None,
    message_args: Optional[Dict[str, str]] = None,
    headers: Optional[Dict[str, str]] = None,
    extra_keys: Optional[Dict[str, Any]] = None
) -> JSONResponse:
    return error(ClientErrors.NOT_FOUND, data, message_args, headers, extra_keys)

def method_not_allowed(
    data: Any = None,
    message_args: Optional[Dict[str, str]] = None,
    headers: Optional[Dict[str, str]] = None,
    extra_keys: Optional[Dict[str, Any]] = None
) -> JSONResponse:
    return error(ClientErrors.METHOD_NOT_ALLOWED, data, message_args, headers, extra_keys)

def conflict(
    data: Any = None,
    message_args: Optional[Dict[str, str]] = None,
    headers: Optional[Dict[str, str]] = None,
    extra_keys: Optional[Dict[str, Any]] = None
) -> JSONResponse:
    return error(ClientErrors.CONFLICT, data, message_args, headers, extra_keys)

# (Add other error helpers like gone, payload_too_large, etc. as needed)