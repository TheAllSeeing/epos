from contextlib import asynccontextmanager
from loguru import logger

@asynccontextmanager
async def log_app_lifecycle(app):
    logger.info(f"Starting up", title=app.title, version=app.version)
    yield
    logger.info(f"Shut down")
