"""
Kafka test publisher for topic order_b2b: sends one message (default: the sample order) and reports delivery.

    python test/send_order_b2b.py [payload_file] [topic]

Uses confluent_kafka.Producer directly (never kafka-console-producer, which sends one message per input line).
Broker: KAFKA_SERVER (default localhost:9092).  The server's debug endpoint is the usual way to send:
    curl "http://localhost:5656/consume_debug/order_b2b?file=docs/requirements/demo_eai/message_formats/order_b2b.json&mode=live"
"""
import os
import sys
from pathlib import Path
from confluent_kafka import Producer

project_dir = Path(__file__).resolve().parent.parent
payload_file = sys.argv[1] if len(sys.argv) > 1 else str(project_dir / "docs/requirements/demo_eai/message_formats/order_b2b.json")
topic = sys.argv[2] if len(sys.argv) > 2 else "order_b2b"
payload = Path(payload_file).read_text()


def delivered(err, msg):
    """Test publisher: reports the broker's acknowledgement."""
    if err:
        print(f"Delivery failed: {err}")
    else:
        print(f"Delivered to {msg.topic()} [partition {msg.partition()}] at offset {msg.offset()}")


producer = Producer({"bootstrap.servers": os.getenv("KAFKA_SERVER", "localhost:9092")})
producer.produce(topic, value=payload.encode("utf-8"), callback=delivered)
producer.flush(10)
