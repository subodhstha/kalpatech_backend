import logging

from django.core.exceptions import (
    ObjectDoesNotExist,
    PermissionDenied as DjangoPermissionDenied,
    ValidationError as DjangoValidationError,
)
from django.db import DatabaseError, IntegrityError
from django.db.models import ProtectedError
from django.http import Http404, JsonResponse
from rest_framework import status
from rest_framework.exceptions import (
    APIException,
    AuthenticationFailed,
    MethodNotAllowed,
    NotAuthenticated,
    NotFound,
    ParseError,
    PermissionDenied,
    Throttled,
    ValidationError as DRFValidationError,
)
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

logger = logging.getLogger("security")
app_logger = logging.getLogger("app")


def _get_client_ip(request):
    if request is None:
        return "unknown"
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "unknown")


def _log_security_event(exc, context, status_code):
    request = context.get("request")
    path = getattr(request, "path", "unknown")
    method = getattr(request, "method", "unknown")
    user = getattr(request, "user", None)
    user_id = getattr(user, "pk", None) if getattr(user, "is_authenticated", False) else "anonymous"
    ip = _get_client_ip(request)
    logger.warning(
        "Security event status=%s code=%s method=%s path=%s user=%s ip=%s",
        status_code,
        getattr(exc, "default_code", type(exc).__name__),
        method,
        path,
        user_id,
        ip,
    )


def custom_exception_handler(exc, context):
    """Centralized DRF exception handler returning consistent, safe API errors."""
    if isinstance(exc, DjangoValidationError):
        detail = exc.message_dict if hasattr(exc, "message_dict") else exc.messages
        exc = DRFValidationError(detail=detail)
    elif isinstance(exc, (Http404, ObjectDoesNotExist)):
        exc = NotFound()
    elif isinstance(exc, DjangoPermissionDenied):
        exc = PermissionDenied()

    response = drf_exception_handler(exc, context)

    if response is not None:
        if response.status_code in (
            status.HTTP_401_UNAUTHORIZED,
            status.HTTP_403_FORBIDDEN,
            status.HTTP_429_TOO_MANY_REQUESTS,
        ):
            _log_security_event(exc, context, response.status_code)

        code = getattr(exc, "default_code", "error")
        if isinstance(exc, DRFValidationError):
            payload = {
                "error": {
                    "code": "validation_error",
                    "message": "Invalid input data.",
                    "details": response.data,
                }
            }
        elif isinstance(exc, Throttled):
            wait = int(exc.wait) if exc.wait is not None else None
            if wait is not None and wait > 0:
                minutes, seconds = divmod(wait, 60)
                if minutes > 0:
                    wait_text = f"{minutes}m {seconds}s" if seconds else f"{minutes}m"
                else:
                    wait_text = f"{seconds}s"
                message = f"Too many requests. Please try again in {wait_text}."
            else:
                message = "Too many requests. Please try again later."
            payload = {
                "error": {
                    "code": "throttled",
                    "message": message,
                    "retry_after": wait,
                }
            }
        elif isinstance(exc, (NotAuthenticated, AuthenticationFailed)):
            payload = {
                "error": {
                    "code": str(code),
                    "message": "Authentication credentials were not provided or are invalid.",
                }
            }
        elif isinstance(exc, PermissionDenied):
            payload = {
                "error": {
                    "code": "permission_denied",
                    "message": "You do not have permission to perform this action.",
                }
            }
        elif isinstance(exc, NotFound):
            payload = {
                "error": {
                    "code": "not_found",
                    "message": "The requested resource was not found.",
                }
            }
        elif isinstance(exc, MethodNotAllowed):
            payload = {
                "error": {
                    "code": "method_not_allowed",
                    "message": "Method not allowed.",
                }
            }
        elif isinstance(exc, ParseError):
            payload = {
                "error": {
                    "code": "parse_error",
                    "message": "Malformed request payload.",
                }
            }
        elif isinstance(exc, APIException):
            message = response.data.get("detail") if isinstance(response.data, dict) else "Request failed."
            payload = {
                "error": {
                    "code": str(code),
                    "message": str(message),
                }
            }
        else:
            payload = {
                "error": {
                    "code": str(code),
                    "message": "Request failed.",
                }
            }

        response.data = payload
        return response

    if isinstance(exc, ProtectedError):
        return Response(
            {
                "error": {
                    "code": "protected_resource",
                    "message": "This record cannot be deleted because it is referenced by other records.",
                }
            },
            status=status.HTTP_409_CONFLICT,
        )

    if isinstance(exc, IntegrityError):
        app_logger.warning("Database integrity error on %s", getattr(context.get("request"), "path", "unknown"))
        return Response(
            {
                "error": {
                    "code": "conflict",
                    "message": "A record with these details already exists or violates data integrity.",
                }
            },
            status=status.HTTP_409_CONFLICT,
        )

    if isinstance(exc, DatabaseError):
        app_logger.exception(
            "Database error on %s %s",
            getattr(context.get("request"), "method", "unknown"),
            getattr(context.get("request"), "path", "unknown"),
        )
        return Response(
            {
                "error": {
                    "code": "database_error",
                    "message": "A database error occurred. Please try again later.",
                }
            },
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    request = context.get("request")
    app_logger.exception(
        "Unhandled exception on %s %s",
        getattr(request, "method", "unknown"),
        getattr(request, "path", "unknown"),
    )
    return Response(
        {
            "error": {
                "code": "internal_error",
                "message": "An unexpected error occurred. Please try again later.",
            }
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )


def custom_404_handler(request, exception=None):
    return JsonResponse(
        {
            "error": {
                "code": "not_found",
                "message": "The requested endpoint was not found.",
            }
        },
        status=status.HTTP_404_NOT_FOUND,
    )


def custom_500_handler(request):
    return JsonResponse(
        {
            "error": {
                "code": "internal_error",
                "message": "An unexpected error occurred. Please try again later.",
            }
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
