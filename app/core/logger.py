import logging

from app.core.config import settings


# sets up the logging format and level from env
def setup_logging():
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


# returns a logger for any file that needs to log stuff
def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)


setup_logging()
logger = get_logger("finbank")
