from fastapi import Request, status
from fastapi.responses import JSONResponse
from loguru import logger
from dataclasses import asdict

from app.business_logic.exceptions import KnownException, ResourceNotFoundException, ConflictException, \
    UnauthorizedAccessException, AuthenticationException, ServiceUnavailableException, BadInputException

# Map exception types to status codes
exception_status_map = {
    AuthenticationException: status.HTTP_401_UNAUTHORIZED,
    UnauthorizedAccessException: status.HTTP_403_FORBIDDEN,
    ResourceNotFoundException: status.HTTP_404_NOT_FOUND,
    ConflictException: status.HTTP_409_CONFLICT,
    BadInputException: status.HTTP_422_UNPROCESSABLE_ENTITY,
    ServiceUnavailableException: status.HTTP_503_SERVICE_UNAVAILABLE,
    KnownException: status.HTTP_500_INTERNAL_SERVER_ERROR
}

async def handle_authentication_error(request: Request, exc: AuthenticationException):
    logger.opt(exception=exc).warning(f"Authentication failed")
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={
            "detail": exc.message,
        },
        headers={"WWW-Authenticate": exc.expected_auth_type},
    )


async def known_exception_handler(request: Request, exc: KnownException):
    # Determine the status code based on the exception type
    for exc_type, code in exception_status_map.items():
        if isinstance(exc, exc_type):
            status_code = code
            break
    else:
        raise ValueError(f"Known exception handler received unknown exception: {exc.__class__.__name__}")

    error_logger = logger.opt(exception=exc)
    response_data = asdict(exc)
    response_data['detail'] = response_data.pop('message')

    if 400 <= status_code < 500:
        error_logger.warning(
            f"Encountered client (4xx) exception",
            transaction_id=getattr(request.state, "transaction_id", None),
            **exc.extra_info
        )
    elif 500 <= status_code < 600:
        error_logger.error(
            f"Encountered server (5xx) exception",
            transaction_id=getattr(request.state, "transaction_id", None),
            **exc.extra_info
        )
        response_data['transaction_id'] = request.state.transaction_id
    else:
        raise ValueError(f"Known exception mapped to status code not between 400 and 600: {status_code}")

    return JSONResponse(
        status_code=status_code,
        content=response_data
    )

async def unknown_exception_handler(request: Request, exc: Exception):
    logger.opt(exception=exc).error("Encountered unknown exception")

    response_data = {
        "detail": "Encountered an unexpected error.",
        "transaction_id": request.state.transaction_id
    }

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=response_data
    )
