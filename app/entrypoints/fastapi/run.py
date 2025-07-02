import uvicorn
from contextvars import ContextVar
from loguru import logger

from app.business_logic.managers.managers import Managers
from app.entrypoints.fastapi.app import Librarian
from app.entrypoints.fastapi.config import ServerConfig
from app.stack_auth_client.config import StackAuthConfig
from app.entrypoints.fastapi.security_handler.security_provider.stack_auth_security_provider import StackAuthSecurityProvider
from app.metrics.publisher import LoguruMetricPublisher

AUTH_HEADER_NAME = 'Authorization'

def run(managers: Managers, server_config: ServerConfig, version: str):
    app = Librarian(managers=managers, metric_publisher=LoguruMetricPublisher(), user_context=ContextVar('current_user'),
                    title=server_config.title, version=version)
    logger.debug(f"Starting server at http://{server_config.host}:{server_config.port}")
    uvicorn.run(app, host=server_config.host, port=server_config.port, log_config=None)