import time
import uuid

from loguru import logger
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for logging all requests and responses."""

    async def dispatch(self, request: Request, call_next):
        # Generate a unique transaction ID using uuid4
        transaction_id = str(uuid.uuid4())

        # Add transaction_id to request.state
        request.state.transaction_id = transaction_id

        # Log the request
        logger.debug(
            f"Request started",
            transaction_id=transaction_id,
            method=request.method,
            url=str(request.url),
            client=request.client.host if request.client else "unknown",
        )

        # Record the start time
        start_time = time.time()

        # Process the request
        try:
            response = await call_next(request)

            # Calculate processing time
            process_time = time.time() - start_time

            # Log the response
            logger.info(
                f"Request completed in {process_time:.4f}s",
                transaction_id=transaction_id,
                method=request.method,
                url=str(request.url),
                status_code=response.status_code,
                process_time=f"{process_time:.4f}s",
            )

            return response
        except Exception as e:
            # Log any exceptions
            process_time = time.time() - start_time
            logger.error(
                f"Request failed in {process_time:.4f}s",
                transaction_id=transaction_id,
                method=request.method,
                url=str(request.url),
                error=str(e),
                process_time=f"{process_time:.4f}s",
                exception=True,
            )
            raise
