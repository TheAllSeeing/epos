from fastapi import Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError, HTTPException
from fastapi.responses import JSONResponse
from loguru import logger
from dataclasses import asdict

from pydantic import BaseModel, ConfigDict
from starlette.routing import NoMatchFound

from app.business_logic.exceptions import KnownException, ResourceNotFoundException, ConflictException, \
    UnauthorizedAccessException, AuthenticationException, ServiceUnavailableException, BadInputException, \
    ForbiddenActionException

# Map exception types to status codes
exception_status_map = {
    AuthenticationException: status.HTTP_401_UNAUTHORIZED,
    UnauthorizedAccessException: status.HTTP_403_FORBIDDEN,
    ForbiddenActionException: status.HTTP_403_FORBIDDEN,
    ResourceNotFoundException: status.HTTP_404_NOT_FOUND,
    ConflictException: status.HTTP_409_CONFLICT,
    BadInputException: status.HTTP_422_UNPROCESSABLE_ENTITY,
    ServiceUnavailableException: status.HTTP_503_SERVICE_UNAVAILABLE,
    KnownException: status.HTTP_500_INTERNAL_SERVER_ERROR
}


async def handle_known_exceptions(request: Request, exc: KnownException):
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
            transaction_id=request.state.transaction_id,
            **exc.extra_info
        )
    elif 500 <= status_code < 600:
        error_logger.error(
            f"Encountered server (5xx) exception",
            transaction_id=request.state.transaction_id,
            **exc.extra_info
        )
        response_data['transaction_id'] = request.state.transaction_id
    else:
        raise ValueError(f"Known exception mapped to status code not between 400 and 600: {status_code}")

    return JSONResponse(
        status_code=status_code,
        content=jsonable_encoder(response_data)
    )


async def handle_http_exception(request: Request, exc: HTTPException):
    error_logger = logger.opt(exception=exc)
    response_data = {'detail': exc.detail}
    if 400 <= exc.status_code < 500:
        error_logger.warning(
            f"Encountered client (4xx) exception",
            transaction_id=request.state.transaction_id,
        )
    elif 500 <= exc.status_code < 600:
        error_logger.error(
            f"Encountered server (5xx) exception",
            transaction_id=request.state.transaction_id,
        )
        response_data['transaction_id'] = request.state.transaction_id
    else:
        raise ValueError(f"HTTPException raised with status code not between 400 and 600: {exc.status_code}")

    return JSONResponse(
        status_code=exc.status_code,
        content=response_data
    )


async def handle_request_validation_exception(request: Request, exc: RequestValidationError):
    logger.opt(exception=exc).warning(
        f"Encountered client (4xx) exception",
        transaction_id=request.state.transaction_id,
    )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=jsonable_encoder({"detail": "Received an invalid input request", "errors": exc.errors()}),
    )


async def handle_nonexisting_route(request: Request, exc: NoMatchFound):
    logger.opt(exception=exc).warning('Received request for nonexisting route', route=request.url)
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={
            'detail': 'No such resource'
        }
    )


async def handle_unknown_exceptions(request: Request, exc: Exception):
    logger.opt(exception=exc).error("Encountered unknown exception")

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Encountered an unexpected error.",
            "transaction_id": request.state.transaction_id
        }
    )
