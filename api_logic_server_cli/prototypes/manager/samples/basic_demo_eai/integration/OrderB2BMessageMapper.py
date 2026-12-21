"""
Feature: Kafka Subscribe Order Integration

  Scenario: Accept inbound orders from sales channel
    Given an inbound order message in JSON format (message_formats/order_b2b.json)
    When the message is received from Kafka topic order_b2b
    Then map Account to Customer by name
    And map Items.Name to Product by name
    And map Items.QuantityOrdered to Item.quantity

Order mapper (Kafka topic order_b2b): maps the order message (JSON) to an Order and its Items.
"""
import json
from database import models
from integration.system.EaiSubscribeMapper import populate_row_from_dict

# Parent-level fields: None = skip (resolved by resolve_lookups, or the child array)
_PARENT_EXCEPTIONS = {
    "Account": None,   # name -> customer_id, resolved by resolve_lookups
    "Items":   None,   # child array, processed below
}

# Child-level fields: None = skip, str = remap to that column
_CHILD_EXCEPTIONS = {
    "Name":            None,         # name -> product_id, resolved by resolve_lookups
    "QuantityOrdered": "quantity",
}


def parse(payload: str, exceptions: dict = None) -> tuple:
    """Order mapper: returns (Order, list[Item]) - plain model rows, NOT (row, src_dict) tuples."""
    data = json.loads(payload)
    parent_row = models.Order()
    populate_row_from_dict(parent_row, data, exceptions=_PARENT_EXCEPTIONS)
    child_rows = []
    for item_dict in data.get('Items', []):
        child_row = models.Item()
        populate_row_from_dict(child_row, item_dict, exceptions=_CHILD_EXCEPTIONS)
        child_rows.append(child_row)
    return parent_row, child_rows
