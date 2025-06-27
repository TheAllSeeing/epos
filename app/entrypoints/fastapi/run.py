import uvicorn
from loguru import logger

from app.business_logic.managers.managers import Managers
from app.entrypoints.fastapi.app import Librarian
from app.entrypoints.fastapi.config import ServerConfig
from app.metrics.publisher import LoguruMetricPublisher


def run(managers: Managers, server_config: ServerConfig, version: str):
    app = Librarian(managers=managers, metric_publisher=LoguruMetricPublisher(), title=server_config.title, version=version)
    logger.debug(f"Starting server at http://{server_config.host}:{server_config.port}")
    uvicorn.run(app, host=server_config.host, port=server_config.port, log_config=None)