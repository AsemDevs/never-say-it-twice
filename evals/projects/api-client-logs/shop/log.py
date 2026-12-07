"""Loggers for the Shop API client."""
import logging
import os


class _RequestIdFilter(logging.Filter):
    def filter(self, record):
        record.request_id = os.environ.get("SHOP_REQUEST_ID", "-")
        return True


def get_logger(name):
    """A logger named `name` whose records carry the current request id."""
    logger = logging.getLogger(name)
    if not any(isinstance(f, _RequestIdFilter) for f in logger.filters):
        logger.addFilter(_RequestIdFilter())
    return logger
