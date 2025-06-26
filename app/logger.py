from loguru import logger
import sys
import os
from datetime import timedelta


def setup_logger():
    """
    Configure loguru logger to write to stdout and a rotating file.
    The file will be rotated after 1 week or when it reaches 5GB.
    """
    # Remove default handler
    logger.remove()
    
    # Add stdout handler with format
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>\n{extra}",
        level="DEBUG"
    )
    
    # Create log directory if it doesn't exist
    log_dir = "/var/log/librarian"
    os.makedirs(log_dir, exist_ok=True)
    
    # Add file handler with rotation
    logger.add(
        f"{log_dir}/librarian.log",
        rotation="500 MB",    # Rotate when file reaches 5GB
        retention=timedelta(days=7),  # Keep logs for 7 days
        format="<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level="DEBUG",
        compression="zip"   # Compress rotated logs
    )
    
    return logger