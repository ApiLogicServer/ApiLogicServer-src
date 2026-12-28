"""
Feature: App Integration

1. When an Order ships, tell the shipping company: send the Order's id to the Kafka topic `order_shipped`.
"""
from integration.system.EaiPublishMapper import serialize_row

SAMPLE = {"id": 1}          # integration/kafka/message_formats/order_shipped.json
FIELD_EXCEPTIONS = {}


def row_to_dict(row):
    """Order mapper: the order_shipped message is the Order's id only."""
    return serialize_row(row, sample=SAMPLE, exceptions=FIELD_EXCEPTIONS)
