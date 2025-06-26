import time
import uuid

from loguru import logger
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for logging all requests and responses."""

    async def dispatch(self, request: Request, call_next):
        transaction_id = self._generate_transaction_id()
        self._store_transaction_id(request, transaction_id)
        self._log_request_start(request, transaction_id)
        start_time = time.time()

        try:
            response = await call_next(request)
            process_time = self._calculate_process_time(start_time)
            self._log_request_success(request, response, transaction_id, process_time)
            return response
        except Exception as e:
            process_time = self._calculate_process_time(start_time)
            self._log_request_failure(request, e, transaction_id, process_time)
            raise

    def _generate_transaction_id(self) -> str:
        return str(uuid.uuid4())

    def _store_transaction_id(self, request: Request, transaction_id: str) -> None:
        request.state.transaction_id = transaction_id

    def _log_request_start(self, request: Request, transaction_id: str) -> None:
        logger.debug(
            f"Request started",
            transaction_id=transaction_id,
            method=request.method,
            url=str(request.url),
            client=request.client.host if request.client else "unknown",
        )

    def _calculate_process_time(self, start_time: float) -> float:
        return time.time() - start_time

    def _log_request_success(self, request: Request, response, transaction_id: str, process_time: float) -> None:
        logger.info(
            f"Request completed in {process_time:.4f}s",
            transaction_id=transaction_id,
            method=request.method,
            url=str(request.url),
            status_code=response.status_code,
            process_time=f"{process_time:.4f}s",
        )

    def _log_request_failure(self, request: Request, exception: Exception, transaction_id: str, process_time: float) -> None:
        logger.error(
            f"Request failed in {process_time:.4f}s",
            transaction_id=transaction_id,
            method=request.method,
            url=str(request.url),
            error=str(exception),
            process_time=f"{process_time:.4f}s",
            exception=True,
        )
