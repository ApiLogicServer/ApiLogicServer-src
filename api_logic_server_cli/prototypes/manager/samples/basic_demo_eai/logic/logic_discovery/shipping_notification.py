"""
Feature: Kafka Publish Shipping Notification

  Scenario: Notify shipping when an order is dispatched
    Given an Order exists
    When date_shipped is set
    Then publish to Kafka topic order_shipping
    And use message_formats/order_shipping.json as the message shape
    And use by-example publish rather than key-only publish

version: 1.0
created: 2026-11-19T19:00:00
created_by: claude-opus-5-5 (valjhuber@gmail.com)
"""

from logic_bank.logic_bank import Rule
from database import models
from integration.kafka import kafka_producer
from integration.kafka.kafka_publish_discovery import order_shipping


def declare_logic():
    """Kafka publish: notify shipping when an order is dispatched (once, when date_shipped is set),
    shaped by example from message_formats/order_shipping.json."""
    Rule.after_flush_row_event(on_class=models.Order, calling=kafka_producer.send_row_to_kafka,
                               when_condition=lambda row: row.date_shipped is not None,
                               with_args={"topic": "order_shipping", "mapper": order_shipping}, name="shipping_publish")
