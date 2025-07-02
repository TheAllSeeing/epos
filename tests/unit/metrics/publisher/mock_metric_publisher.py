from typing import List

from app.ports.metrics.publisher.metric_publisher import MetricPublisher
from app.models.metric import Metric


class MockMetricPublisher(MetricPublisher):
    """Mock implementation of MetricPublisher for testing."""

    def __init__(self):
        self.published_metrics: List[Metric] = []

    def publish(self, metric: Metric) -> None:
        """
        Record the metric in the published_metrics list.
        
        Args:
            metric: The metric to publish
        """
        self.published_metrics.append(metric)

    def get_published_metrics(self) -> List[Metric]:
        """
        Get all published metrics.
        
        Returns:
            List of published metrics
        """
        return self.published_metrics

    def clear(self) -> None:
        """Clear all published metrics."""
        self.published_metrics.clear()