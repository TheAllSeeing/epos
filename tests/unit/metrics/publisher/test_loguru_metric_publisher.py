import io
import json

import pytest
import sys
from loguru import logger

from app.metrics.publisher.loguru_metric_publisher import LoguruMetricPublisher
from app.models.metric import Metric, MetricType


class TestLoguruMetricPublisher:
    """Tests for the LoguruMetricPublisher."""

    @pytest.fixture
    def log_output(self):
        """Fixture to capture loguru logs."""
        # Create a string IO object to capture logs
        string_io = io.StringIO()
        # Add a handler that writes to the string IO
        handler_id = logger.add(string_io, level="DEBUG", serialize=True)
        yield string_io
        # Remove the handler after the test
        logger.remove(handler_id)

    def test_publish_request_metric(self, log_output):
        """Test publishing a request metric."""
        # Create a publisher
        publisher = LoguruMetricPublisher()

        # Create a request metric
        metric = Metric(
            type=MetricType.REQUEST,
            detail="Test request metric",
            test_key="test_value"
        )

        # Publish the metric
        publisher.publish(metric)

        # Get the captured log output
        output_log = json.loads(log_output.getvalue())['record']

        # Check that the metric was logged at DEBUG level
        assert output_log['message'] == "Test request metric"
        assert output_log['extra'].get('test_key') == "test_value"
        assert output_log['level']['name'] == "DEBUG"

    def test_publish_response_metric(self, log_output):
        """Test publishing a response metric."""
        # Create a publisher
        publisher = LoguruMetricPublisher()

        # Create a response metric
        metric = Metric(
            type=MetricType.RESPONSE,
            detail="Test response metric",
            test_key="test_value"
        )

        # Publish the metric
        publisher.publish(metric)

        # Get the captured log output
        # Get the captured log output
        output_log = json.loads(log_output.getvalue())['record']

        # Check that the metric was logged at DEBUG level
        assert output_log['message'] == "Test response metric"
        assert output_log['extra'].get('test_key') == "test_value"
        assert output_log['level']['name'] == "INFO"
