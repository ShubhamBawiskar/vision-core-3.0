import os
import json


class Config:
    """
    Central configuration object for a Vision V2 microservice.

    Holds Kafka connection settings, service identity,
    topic-partition mappings, and optional MongoDB connection.
    """

    def __init__(self, **kwargs) -> None:
        self.SERVICE_ID = kwargs.get("SERVICE_ID", "")
        self.SERVICE_NAME = kwargs["SERVICE_NAME"]
        self.SERVICE_CATEGORY = kwargs["SERVICE_CATEGORY"]

        # Kafka
        self.KAFKA_SERVERS = kwargs["KAFKA_SERVERS"]
        self.KAFKA_SECURITY_PROTOCOL = kwargs["KAFKA_SECURITY_PROTOCOL"]
        self.KAFKA_SASL_USERNAME = kwargs["KAFKA_SASL_USERNAME"]
        self.KAFKA_SASL_PASSWORD = kwargs["KAFKA_SASL_PASSWORD"]
        self.KAFKA_SASL_MECHANISM = kwargs["KAFKA_SASL_MECHANISM"]
        self.KAFKA_AUTO_OFFSET_RESET = kwargs["KAFKA_AUTO_OFFSET_RESET"]
        self.KAFKA_CONSUMER_GROUP = kwargs["KAFKA_CONSUMER_GROUP"]
        self.PRODUCER_TOPIC_PARTITION_MAPPING = kwargs["PRODUCER_TOPIC_PARTITION_MAPPING"]
        self.CONSUMER_PRODUCER_TOPIC_PARTITION_MAPPING = kwargs["CONSUMER_PRODUCER_TOPIC_PARTITION_MAPPING"]

        # Topics
        self.INTRA_COMM_TOPIC = kwargs["INTRA_COMM_TOPIC"]
        self.EVENT_LOG_TOPIC = kwargs["EVENT_LOG_TOPIC"]
        self.EVENT_LOG_TOPIC_SOCKET = kwargs.get("EVENT_LOG_TOPIC_SOCKET", "socket_management")

        # Service mounts (optional)
        self.SERVICE_MOUNTS = kwargs.get("SERVICE_MOUNTS", {})

        # Database (optional) — connects only if DATABASE_SETTINGS is provided
        self.DATABASE_SETTINGS = kwargs.get("DATABASE_SETTINGS", None)
        self.MONGO_CONNECTION = None

        if self.DATABASE_SETTINGS:
            try:
                from mongoengine import connect
                self.MONGO_CONNECTION = connect(
                    db=self.DATABASE_SETTINGS["DATABASE_NAME"],
                    username=self.DATABASE_SETTINGS["DATABASE_USERNAME"],
                    password=self.DATABASE_SETTINGS["DATABASE_PASSWORD"].replace("%40", "@"),
                    host=self.DATABASE_SETTINGS["DATABASE_HOST"],
                    port=self.DATABASE_SETTINGS["DATABASE_PORT"],
                )
            except ImportError:
                raise ImportError(
                    "mongoengine is required for database support. "
                    "Install it with: pip install mongoengine"
                )


def load_config_from_json(json_file_path=None):
    """
    Load configuration from environment variables prefixed with VISION_.

    If an envs.json file exists in the current working directory, its values
    are injected into os.environ first. Then all VISION_* env vars are collected,
    the prefix is stripped, and the resulting dict is returned.

    Args:
        json_file_path: Optional path to the envs.json file. Defaults to
                        os.path.join(os.getcwd(), "envs.json").

    Returns:
        dict: Configuration key-value pairs with the VISION_ prefix removed.
    """
    if json_file_path is None:
        json_file_path = os.path.join(os.getcwd(), "envs.json")

    if os.path.exists(json_file_path):
        with open(json_file_path, "r") as f:
            data = json.load(f)
            for key, val in data.items():
                os.environ[key] = str(val) if type(val) != dict else json.dumps(val)

    envs = {}
    for key, val in list(os.environ.items()):
        try:
            val = json.loads(val)
            if type(val) == str:
                val = json.loads(val.replace("'", '"'))
        except Exception:
            pass
        if key.find("VISION") != -1:
            envs.update({key.split("VISION_")[-1]: val})
            del os.environ[key]

    if "KAFKA_CONSUMER_GROUP" not in envs or not envs["KAFKA_CONSUMER_GROUP"]:
        envs["KAFKA_CONSUMER_GROUP"] = envs["SERVICE_NAME"]

    return envs
