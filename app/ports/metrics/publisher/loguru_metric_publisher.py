from loguru import logger

from app.models.metric import Metric, MetricType
from app.ports.metrics.publisher.metric_publisher import MetricPublisher


LEVEL_MAPPING = {
    MetricType.REQUEST: 'DEBUG',
    MetricType.RESPONSE: 'INFO'
}

class LoguruMetricPublisher(MetricPublisher):
    """Implementation of MetricPublisher that logs metrics using loguru."""

    def publish(self, metric: Metric) -> None:
        """
        Publish a metric using loguru.

        Args:
            metric: The metric to publish
        """
        # Determine log level based on metric type
        log_level = LEVEL_MAPPING[metric.type]
        logger.log(log_level, metric.detail, **metric.model_extra)
