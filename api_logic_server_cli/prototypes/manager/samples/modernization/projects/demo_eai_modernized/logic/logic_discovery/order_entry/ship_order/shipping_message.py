"""
Feature: Shipping Message

**R8. Publish shipped orders.** When an order's `date_shipped` is set (changed to a non-null value, or the order is inserted already shipped), the order is published to Kafka topic `order_shipping`, once the transaction commits (not if it rolls back). Message: `message_formats/order_shipping.json`: `order_id`, `order_date` (`CreatedOn`, as text), `customer_name`, `total` (`amount_total`), and `items` (each item's `quantity`, `product_name`, `unit_price`, in item id order).
**Pattern:** integration side effect.

- With no broker configured (`KAFKA_SERVER` unset), the message is recorded but not sent ("simulated" mode), and `GET /kafka_log` lists what was published.
- A failed delivery is logged, not raised: the order stays shipped.

**Decision for the build (2026-12-01):** publish only when `date_shipped` goes from null to a date (or the order is inserted shipped); changing one ship date to another does not publish again.

version: 1.0
created: 2026-12-01
created_by: claude-opus-5-5
"""
from logic_bank.logic_bank import Rule
from logic_bank.exec_row_logic.logic_row import LogicRow
from database import models


def _publish_order_shipping(row: models.Order, old_row: models.Order, logic_row: LogicRow):
    """Order publish: sends the shipped Order to Kafka topic order_shipping, shaped as
    message_formats/order_shipping.json; with no broker it is recorded for GET /kafka_log (simulated)."""
    from integration.kafka.kafka_publish_discovery import order_shipping
    order_shipping.publish(logic_row)


def declare_logic():
    Rule.after_flush_row_event(on_class=models.Order, calling=_publish_order_shipping,
                               when_condition=lambda row: row.date_shipped is not None, name="shipping_publish")  # R8
