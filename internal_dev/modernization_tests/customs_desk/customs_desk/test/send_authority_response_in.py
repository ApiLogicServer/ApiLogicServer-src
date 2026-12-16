"""
Kafka test publisher: sends one authority response message (default: docs/sample_data/sample_authority_response_in.json)
to topic authority_response_in.  Run from the project root:  python test/send_authority_response_in.py [file] [bootstrap]
"""
import sys
from confluent_kafka import Producer

file = sys.argv[1] if len(sys.argv) > 1 else "docs/sample_data/sample_authority_response_in.json"
bootstrap = sys.argv[2] if len(sys.argv) > 2 else "localhost:9092"
payload = open(file).read()


def _delivered(err, msg):
    """Kafka test publisher: reports the delivery of the message."""
    print(f"delivery failed: {err}" if err else f"delivered to {msg.topic()} [{msg.partition()}] @ {msg.offset()}")


producer = Producer({"bootstrap.servers": bootstrap})
producer.produce("authority_response_in", value=payload.encode("utf-8"), callback=_delivered)
producer.flush(10)
