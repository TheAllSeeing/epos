import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

from app.ports.metrics.publisher.metric_publisher import MetricPublisher
from app.models.metric import Metric, MetricType


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for logging all requests and responses."""

    def __init__(self, app, metric_publisher: MetricPublisher):
        super().__init__(app)
        self.metric_publisher = metric_publisher

    async def dispatch(self, request: Request, call_next):
        transaction_id = self._generate_transaction_id()
        self._store_transaction_id(request, transaction_id)
        self._publish_request_metric(request, transaction_id)
        start_time = time.time()

        try:
            response = await call_next(request)
            process_time = self._calculate_process_time(start_time)
            self._publish_response_success_metric(request, response, transaction_id, process_time)
            return response
        except Exception as e:
            process_time = self._calculate_process_time(start_time)
            self._publish_response_failure_metric(request, e, transaction_id, process_time)
            raise

    def _generate_transaction_id(self) -> str:
        return str(uuid.uuid4())

    def _store_transaction_id(self, request: Request, transaction_id: str) -> None:
        request.state.transaction_id = transaction_id

    def _publish_request_metric(self, request: Request, transaction_id: str) -> None:
        metric = Metric(
            type=MetricType.REQUEST,
            detail="Request started",
            transaction_id=transaction_id,
            method=request.method,
            url=str(request.url),
            client=request.client.host if request.client else "unknown",
        )
        self.metric_publisher.publish(metric)

    def _calculate_process_time(self, start_time: float) -> float:
        return time.time() - start_time

    def _publish_response_success_metric(self, request: Request, response, transaction_id: str, process_time: float) -> None:
        metric = Metric(
            type=MetricType.RESPONSE,
            detail=f"Request completed in {process_time:.4f}s",
            transaction_id=transaction_id,
            method=request.method,
            url=str(request.url),
            status_code=response.status_code,
            process_time=f"{process_time:.4f}s",
        )
        self.metric_publisher.publish(metric)

    def _publish_response_failure_metric(self, request: Request, exception: Exception, transaction_id: str, process_time: float) -> None:
        metric = Metric(
            type=MetricType.RESPONSE,
            detail=f"Request failed in {process_time:.4f}s",
            transaction_id=transaction_id,
            method=request.method,
            url=str(request.url),
            error=str(exception),
            process_time=f"{process_time:.4f}s",
            exception=True,
        )
        self.metric_publisher.publish(metric)
