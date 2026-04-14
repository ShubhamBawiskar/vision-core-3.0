from confluent_kafka import Consumer, KafkaError, TopicPartition
import json
import queue
import datetime
import copy

from vision_core.config import get_config
from vision_core.utils import console_logger


class KafkaConsumerHandler:
    def __init__(self) -> None:
        config = get_config()
        self.config = {
            "bootstrap.servers": config.KAFKA_SERVERS,
            "security.protocol": config.KAFKA_SECURITY_PROTOCOL,
            "sasl.username": config.KAFKA_SASL_USERNAME,
            "sasl.password": config.KAFKA_SASL_PASSWORD,
            "sasl.mechanism": config.KAFKA_SASL_MECHANISM,
            "auto.offset.reset": config.KAFKA_AUTO_OFFSET_RESET,
            "group.id": config.KAFKA_CONSUMER_GROUP,
            "max.poll.interval.ms": 600000,  # 10 minutes
            "session.timeout.ms": 30000,  # 30 seconds
            "heartbeat.interval.ms": 10000,  # 10 seconds
            "enable.auto.commit": False,
        }
        self.consumer = Consumer(**self.config)
        self.message_queue = queue.Queue(maxsize=1000)

    def tuple_to_dict(self, data):
        result = {}
        for key, value in data:
            try:
                decoded_value = json.loads(value.decode("utf-8"))
            except (json.JSONDecodeError, AttributeError):
                decoded_value = (
                    value.decode("utf-8") if isinstance(value, bytes) else value
                )
            result[key] = decoded_value
        return result

    def consume_from_source(self, topic, partition, offset):
        self.config["group.id"] = "consume_data"
        consumer = Consumer(**self.config)

        partition = TopicPartition(
            topic=topic,
            partition=int(partition),
            offset=int(offset),
        )

        consumer.assign([partition])
        while True:
            message = consumer.poll()
            frame = message.value()
            if message.offset() != offset:
                print(
                    f"*** IMAGE NOT FOUND (Offset reset to - {message.offset()} "
                    f"| Original offset - {offset}) ***"
                )
                frame = None

            consumer.close()
            return frame

    def consume_data(self, func) -> None:
        config = get_config()
        partitions = []
        # Prime metadata
        self.consumer.list_topics(timeout=10)

        if config.CONSUMER_PRODUCER_TOPIC_PARTITION_MAPPING:
            for topic_name in config.CONSUMER_PRODUCER_TOPIC_PARTITION_MAPPING:
                if any(config.CONSUMER_PRODUCER_TOPIC_PARTITION_MAPPING[topic_name]):
                    for partition in config.CONSUMER_PRODUCER_TOPIC_PARTITION_MAPPING[
                        topic_name
                    ]:
                        _, high_offset = self.consumer.get_watermark_offsets(
                            TopicPartition(topic_name, int(partition))
                        )
                        partitions.append(
                            TopicPartition(topic_name, int(partition), high_offset),
                        )
        partitions.append(TopicPartition(config.INTRA_COMM_TOPIC, 0))

        self.consumer.assign(partitions)

        while True:
            message = self.consumer.poll(0.01)

            if message is None:
                continue
            elif message.error():
                if message.error().code() == KafkaError._PARTITION_EOF:
                    console_logger.error("Error occurred: End of partition")
                else:
                    console_logger.error(
                        "Error occurred: {}".format(message.error().str())
                    )
            else:
                data = json.loads(message.value())

                if message.topic() != config.INTRA_COMM_TOPIC:
                    data["data"]["timeStamp"]["usecaseIn"] = (
                        datetime.datetime.utcnow().strftime("%d-%m-%Y %H:%M:%S.%f")
                    )
                else:
                    data = {"data": copy.deepcopy(data)}
                data["data"]["topic_name"] = message.topic()
                func(**data["data"])
                del data

    def consume_events(self, func):
        config = get_config()
        console_logger.debug(config.INTRA_COMM_TOPIC)
        _, high_offset = self.consumer.get_watermark_offsets(
            TopicPartition(config.INTRA_COMM_TOPIC, 0)
        )
        self.consumer.assign(
            [TopicPartition(config.INTRA_COMM_TOPIC, 0, high_offset)]
        )
        while True:
            message = self.consumer.poll(0.01)
            if message is None:
                continue
            elif message.error():
                if message.error().code() == KafkaError._PARTITION_EOF:
                    console_logger.error("Error occurred: End of partition")
                else:
                    console_logger.error(
                        "Error occurred: {}".format(message.error().str())
                    )
            else:
                data = json.loads(message.value())

                data["data"]["timeStamp"]["usecaseIn"] = (
                    datetime.datetime.utcnow().strftime("%d-%m-%Y %H:%M:%S.%f")
                )
                func(**data["data"])
                del data
