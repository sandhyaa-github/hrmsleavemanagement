# utils/kafka_producer.py
import os
import json
from kafka import KafkaProducer

BOOTSTRAP = os.getenv('KAFKA_BOOTSTRAP', 'localhost:9092')

_producer = None
def get_producer():
    global _producer
    if _producer is None:
        _producer = KafkaProducer(
            bootstrap_servers=[BOOTSTRAP],
            value_serializer=lambda v: json.dumps(v).encode('utf-8'),
            retries=5
        )
    return _producer

def publish(topic, payload):
    p = get_producer()
    p.send(topic, payload)
    p.flush()
