"""
Kafka test publisher for the order_b2b pipeline: sends one message file to a topic and reports delivery.

    python test/send_order_b2b.py [file] [topic] [bootstrap]
    defaults: docs/requirements/order_entry/message_formats/order_b2b.json  order_b2b  localhost:9092

The usual way to send is the debug endpoint (mode=live); this is the standalone tool.
"""
import sys
from pathlib import Path
from confluent_kafka import Producer

file = sys.argv[1] if len(sys.argv) > 1 else "docs/requirements/order_entry/message_formats/order_b2b.json"
topic = sys.argv[2] if len(sys.argv) > 2 else "order_b2b"
bootstrap = sys.argv[3] if len(sys.argv) > 3 else "localhost:9092"


def delivered(err, msg):
    """Delivery report: prints where the message landed, or why it did not."""
    print(f"delivery failed: {err}" if err else f"delivered to {msg.topic()} [{msg.partition()}] @ offset {msg.offset()}")


producer = Producer({"bootstrap.servers": bootstrap})
producer.produce(topic, value=Path(file).read_text(encoding="utf-8").encode("utf-8"), callback=delivered)
left = producer.flush(timeout=10)
sys.exit(1 if left else 0)
