"""
**App Integration:**

1. When an Order ships, tell the shipping company: send the Order's id to the Kafka topic `order_shipped`.

version: 1.0
created: 2026-12-28T06:20:50Z
created_by: claude-opus-5-5 (Claude Code)
"""

from logic_bank.logic_bank import Rule
from database import models
from integration.kafka import kafka_producer
from integration.kafka.kafka_publish_discovery import order_shipped


def declare_logic():
    """Business logic rules for App Integration."""
    Rule.after_flush_row_event(on_class=models.Order, calling=kafka_producer.send_row_to_kafka, when_condition=lambda row: row.date_shipped is not None, with_args={"topic": "order_shipped", "mapper": order_shipped, "deferred": True}, name="shipping_publish")
