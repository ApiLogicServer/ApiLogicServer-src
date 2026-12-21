"""
Feature: Kafka Publish Shipping Notification

  Scenario: Notify shipping when an order is dispatched
    Given an Order exists
    When date_shipped is set
    Then publish to Kafka topic order_shipping
    And use message_formats/order_shipping.json as the message shape
    And use by-example publish rather than key-only publish
"""
from logic_bank.logic_bank import Rule
from database import models
from integration.kafka import kafka_producer
from integration.kafka.kafka_publish_discovery import order_shipping


def declare_logic():
    """Publish the shipped Order to Kafka, shaped by message_formats/order_shipping.json."""
    Rule.after_flush_row_event(on_class=models.Order, calling=kafka_producer.send_row_to_kafka,
                               when_condition=lambda row: row.date_shipped is not None,
                               with_args={"topic": "order_shipping", "mapper": order_shipping}, name="shipping_publish")
