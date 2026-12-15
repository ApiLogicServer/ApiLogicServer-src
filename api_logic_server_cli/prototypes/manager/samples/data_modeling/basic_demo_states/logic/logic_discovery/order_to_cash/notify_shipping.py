"""
Notify Shipping:
    1. Publish the Order to Kafka topic 'order_shipping' when it is Shipped.

version: 1.0
created: 2026-12-14T20:50:00
created_by: claude-opus-5-5 (Claude Code)
"""

from logic_bank.logic_bank import Rule
from database import models
from integration.kafka import kafka_producer


def declare_logic():
    """Publish the shipped Order to Kafka (whole row, no mapper)."""
    Rule.after_flush_row_event(on_class=models.Order, calling=kafka_producer.send_row_to_kafka,
                               when_condition=lambda row: row.fulfillment_status == 'Shipped',
                               with_args={"topic": "order_shipping"}, name="shipping_publish")
