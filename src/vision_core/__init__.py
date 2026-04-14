"""
Vision Core — Shared Kafka and logging library for Vision V2 microservices.

Quick Start:
    from vision_core.config import init_config
    config = init_config()  # reads envs.json from cwd

    from vision_core.kafka import Connector
    from vision_core.utils import console_logger
"""

__version__ = "2.1.0"
