# Vision Core

Shared **Kafka** and **logging** library for Vision V2 microservices.

## What's Inside

| Module | Description |
|---|---|
| `vision_core.config` | Environment/config loading from `envs.json` (Kafka settings, service identity) |
| `vision_core.kafka` | Kafka consumer, producer, topic admin, and the `Connector` orchestrator |
| `vision_core.utils` | Logger setup (`console_logger`, `setup_logger`) |

## Installation

### From Git (recommended for Docker)
```bash
pip install git+https://github.com/ShubhamAnvex/vision-core.git@main
```

### Editable install (local development)
```bash
pip install -e /path/to/vision-core
```

## Quick Start

```python
# main.py of any use case
from vision_core.config import init_config

# Initialize config (reads envs.json from cwd)
config = init_config()

# Now import everything else
from vision_core.kafka import Connector
from vision_core.utils import console_logger

connector = Connector()
# ... your use-case-specific code
connector.run()
```
