import logging


# Fixed logger name — ensures all getLogger calls return the SAME object
_LOGGER_NAME = "vision_core_console"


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

    logger_name = name or (f"{service_name}_console_logger" if service_name else _LOGGER_NAME)
    logger = logging.getLogger(logger_name)
    logger.setLevel(level)

    # Avoid adding duplicate handlers on repeated calls
    if not logger.handlers:
        logger.addHandler(handler)

    return logger


def init_logger(service_name):
    """
    Initialize the global console logger with a service name.
    Call this once in your main.py before using console_logger.

    Since console_logger is the same Python object across all imports,
    reconfiguring it here updates the format everywhere.

    Args:
        service_name: The service name to include in log output.

    Returns:
        logging.Logger: The reconfigured console logger.
    """
    logger = logging.getLogger(_LOGGER_NAME)

    # Clear the default handler, replace with service-name-tagged format
    logger.handlers.clear()

    fmt = (
        "%(asctime)s,%(msecs)d %(levelname)-8s "
        "[{}: %(pathname)s:%(filename)s:%(lineno)d] %(message)s".format(service_name)
    )
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter(fmt))
    logger.addHandler(handler)

    return logger


# Module-level console logger — available immediately on import.
# All imports of console_logger get the SAME object.
# Call init_logger(service_name) in main.py to add SERVICE_NAME to the format.
console_logger = logging.getLogger(_LOGGER_NAME)
console_logger.setLevel(logging.DEBUG)

# Add a basic handler until init_logger is called
_default_handler = logging.StreamHandler()
_default_handler.setFormatter(
    logging.Formatter("%(asctime)s,%(msecs)d %(levelname)-8s [%(pathname)s:%(lineno)d] %(message)s")
)
console_logger.addHandler(_default_handler)
