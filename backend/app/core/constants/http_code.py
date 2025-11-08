from enum import IntEnum

# --- Success Codes (2xx) ---
class Success(IntEnum):
    OK = 200
    CREATED = 201
    ACCEPTED = 202
    NO_CONTENT = 204
    RESET_CONTENT = 205
    PARTIAL_CONTENT = 206
    MULTI_STATUS = 207
    ALREADY_REPORTED = 208
    IM_USED = 226

# --- Client Error Codes (4xx) ---
class ClientErrors(IntEnum):
    BAD_REQUEST = 400
    UNAUTHORIZED = 401
    PAYMENT_REQUIRED = 402
    FORBIDDEN = 403
    NOT_FOUND = 404
    METHOD_NOT_ALLOWED = 405
    CONFLICT = 409
    GONE = 410
    PAYLOAD_TOO_LARGE = 413
    UNPROCESSABLE_ENTITY = 422

# --- Server Error Codes (5xx) ---
class ServerErrors(IntEnum):
    INTERNAL_SERVER_ERROR = 500
    NOT_IMPLEMENTED = 501
    BAD_GATEWAY = 502
    SERVICE_UNAVAILABLE = 503
    GATEWAY_TIMEOUT = 504

# --- Message Template Map ---
# Maps the enum members (which are also ints) to their message templates
MESSAGES = {
    Success.OK: "OK",
    Success.CREATED: "Created",
    Success.ACCEPTED: "Accepted",
    Success.NO_CONTENT: "No Content",
    Success.RESET_CONTENT: "Reset Content",
    Success.PARTIAL_CONTENT: "Partial Content",
    Success.MULTI_STATUS: "Multi Status",
    Success.ALREADY_REPORTED: "Already Reported",
    Success.IM_USED: "IM Used",

    ClientErrors.BAD_REQUEST: '{error}',
    ClientErrors.UNAUTHORIZED: "Unauthorized",
    ClientErrors.PAYMENT_REQUIRED: "Payment Required",
    ClientErrors.FORBIDDEN: "Forbidden",
    ClientErrors.NOT_FOUND: 'Not Found: {error}',
    ClientErrors.UNPROCESSABLE_ENTITY: 'Validation Error: {error}',
    ClientErrors.METHOD_NOT_ALLOWED: "Method Not Allowed",
    ClientErrors.CONFLICT: "{error}",
    ClientErrors.GONE: "Gone",
    ClientErrors.PAYLOAD_TOO_LARGE: "Payload Too Large",

    ServerErrors.INTERNAL_SERVER_ERROR: 'Internal Server Error: {error}',
    ServerErrors.NOT_IMPLEMENTED: "Not Implemented",
    ServerErrors.BAD_GATEWAY: "Bad Gateway",
    ServerErrors.SERVICE_UNAVAILABLE: "Service Unavailable",
    ServerErrors.GATEWAY_TIMEOUT: "Gateway Timeout",
}