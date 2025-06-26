from loguru import logger
import sys
import os
from datetime import timedelta


def setup_logger():
    """
    Configure loguru logger to write to stdout and a rotating file.
    The file will be rotated after 1 week or when it reaches 5GB.
    """
    _remove_default_handler()
    _add_stdout_handler()
    log_dir = _create_log_directory()
    _add_file_handler(log_dir)

    return logger


def _remove_default_handler():
    """Remove the default logger handler."""
    logger.remove()


def _add_stdout_handler():
    """Add a handler to output logs to stdout."""
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>\n{extra}",
        level="DEBUG"
    )


def _create_log_directory():
    """Create the log directory if it doesn't exist."""
    log_dir = "/var/log/librarian"
    os.makedirs(log_dir, exist_ok=True)
    return log_dir


def _add_file_handler(log_dir):
    """Add a file handler with rotation, retention, and compression."""
    logger.add(
        f"{log_dir}/librarian.log",
        rotation="500 MB",
        retention=timedelta(days=7),
        format="<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level="DEBUG",
        compression="zip"
    )
