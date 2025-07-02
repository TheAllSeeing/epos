from abc import ABC, abstractmethod

from app.models.metric import Metric


class MetricPublisher(ABC):
    """Abstract base class for publishing metrics."""

    @abstractmethod
    def publish(self, metric: Metric) -> None:
        """
        Publish a metric.
        
        Args:
            metric: The metric to publish
        """
        pass