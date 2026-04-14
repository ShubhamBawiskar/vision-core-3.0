import logging


_logger_instance = None


def setup_logger(service_name=None, name=None, log_file=None, level=logging.DEBUG):
    """
    Set up a logger with a standard format.

    Args:
        service_name: The service name to include in log format. If None, uses a generic format.
        name: Logger name. Defaults to '{service_name}_console_logger'.
        log_file: Optional file path to log to. If None, logs to stderr.
        level: Logging level. Defaults to DEBUG.

    Returns:
        logging.Logger: Configured logger instance.
    """
    if service_name:
        fmt = (
            "%(asctime)s,%(msecs)d %(levelname)-8s "
            "[{}: %(pathname)s:%(filename)s:%(lineno)d] %(message)s".format(service_name)
        )
    else:
        fmt = (
            "%(asctime)s,%(msecs)d %(levelname)-8s "
            "[%(pathname)s:%(lineno)d] %(message)s"
        )

    formatter = logging.Formatter(fmt)

    if log_file:
        handler = logging.FileHandler(log_file)
    else:
        handler = logging.StreamHandler()
    handler.setFormatter(formatter)

    logger_name = name or (f"{service_name}_console_logger" if service_name else "vision_core_logger")
    logger = logging.getLogger(logger_name)
    logger.setLevel(level)

    # Avoid adding duplicate handlers on repeated calls
    if not logger.handlers:
        logger.addHandler(handler)

    return logger


def get_console_logger():
    """
    Get (or create) the global console logger.

    On first call before config is initialized, returns a basic logger.
    After init_config() has been called, returns a logger tagged with the service name.
    """
    global _logger_instance
    if _logger_instance is not None:
        return _logger_instance

    # Return a basic logger until config is ready
    _logger_instance = setup_logger()
    return _logger_instance


def init_logger(service_name):
    """
    Re-initialize the global console logger with the service name.
    Called internally by init_config().
    """
    global _logger_instance
    _logger_instance = setup_logger(service_name=service_name)
    return _logger_instance


# Module-level accessor — works before and after config init
console_logger = get_console_logger()
