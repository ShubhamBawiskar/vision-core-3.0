from vision_core.config.settings import Config, load_config_from_json

# Module-level config singleton — None until init_config() is called
_config = None


def init_config(json_file_path=None):
    """
    Initialize the global Config singleton.

    Must be called once at the start of your microservice (typically in main.py)
    before importing any other vision_core modules that depend on config.

    Args:
        json_file_path: Optional path to envs.json. Defaults to cwd/envs.json.

    Returns:
        Config: The initialized config instance.
    """
    global _config
    envs = load_config_from_json(json_file_path)
    _config = Config(**envs)

    # Re-initialize the logger with the service name now that config is available
    from vision_core.utils.logger import init_logger
    init_logger(_config.SERVICE_NAME)

    return _config


def get_config():
    """
    Get the current Config singleton.

    Raises:
        RuntimeError: If init_config() has not been called yet.
    """
    if _config is None:
        raise RuntimeError(
            "Config not initialized. Call vision_core.config.init_config() first "
            "(typically at the top of your main.py)."
        )
    return _config


__all__ = ["Config", "init_config", "get_config", "load_config_from_json"]
