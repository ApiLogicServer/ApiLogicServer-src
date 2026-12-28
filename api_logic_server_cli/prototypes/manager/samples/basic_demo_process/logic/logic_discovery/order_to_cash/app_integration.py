"""
**Process: Order to Cash**

**App Integration:**

1. When an Order ships, tell the shipping company: send the Order's id
   to the Kafka topic `order_shipped`.

version: 1.0
created: 2026-12-26
created_by: claude-opus-5-6 (Claude Code)
"""

from logic_bank.logic_bank import Rule
from database import models
from integration.kafka import kafka_producer


def _send_order_shipped(row: models.Order, old_row: models.Order, logic_row):
    """Order event (after flush): an Order that becomes Shipped is announced on the Kafka topic order_shipped. The message
    is the Order's key, {"id": 12}: the receiver reads the rest through the API. To send more, pass a mapper
    (integration/kafka/kafka_publish_discovery/). deferred=True: the message is saved in
    sys_outbox with the Order, sent right after the commit, and retried until it is sent (integration/kafka/outbox.py).
    With no Kafka configured, the message is logged, not sent."""
    kafka_producer.publish_kafka_message(topic="order_shipped", logic_row=logic_row, deferred=True)


def declare_logic():
    """Business logic rules for App Integration."""

    # 1. Once, when the Order becomes Shipped (when_condition: not again on later changes to a Shipped Order)
    Rule.after_flush_row_event(on_class=models.Order, calling=_send_order_shipped, when_condition=lambda row: row.order_status == 'Shipped', name="send_order_shipped")
