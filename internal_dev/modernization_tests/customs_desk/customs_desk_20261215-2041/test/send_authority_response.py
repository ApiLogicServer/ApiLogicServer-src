"""
Kafka test publisher: sends one authority response to topic authority_response (customs_desk, R18).

    python test/send_authority_response.py [payload_file] [topic]
    defaults: docs/sample_data/sample_authority_response.json, authority_response; broker KAFKA_SERVER or localhost:9092
"""
import os
import sys
from confluent_kafka import Producer


def main():
    """Test publisher authority_response: publishes the payload file and reports the delivery."""
    payload_file = sys.argv[1] if len(sys.argv) > 1 else "docs/sample_data/sample_authority_response.json"
    topic = sys.argv[2] if len(sys.argv) > 2 else "authority_response"
    producer = Producer({"bootstrap.servers": os.getenv("KAFKA_SERVER", "localhost:9092")})
    payload = open(payload_file, encoding="utf-8").read()

    def delivered(err, msg):
        print(f"delivery failed: {err}" if err else f"delivered to {msg.topic()} [{msg.partition()}] @ {msg.offset()}")

    producer.produce(topic=topic, value=payload.encode("utf-8"), callback=delivered)
    producer.flush(10)


if __name__ == "__main__":
    main()
