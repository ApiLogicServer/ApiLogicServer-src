"""
Feature: B2B Order Intake

**R9. Orders arrive as partner messages.** A partner order (`message_formats/order_b2b.json`) arrives on Kafka topic `order_b2b`, or by `POST /OrderB2B` (JSON body), and becomes one order with its items:
- `Account` → the order's customer, found by `name`
- `Notes` → `notes`
- `CreatedOn` = today's date
- each entry of `Items`: `Name` → the item's product, found by `name`; `QuantityOrdered` → `quantity`

Prices, amounts, totals, balance and the credit check then follow from R1–R7: a B2B order that exceeds the customer's credit is rejected like any other.
**Pattern:** inbound messages.

**R10. B2B message validation.** The whole message is rejected (nothing saved) when:
- the customer is unknown: `unknown customer: '<Account>'` (HTTP 422)
- `Items` is missing or empty: `order has no Items` (HTTP 400)
- a product is unknown: `unknown product: '<Name>'` (HTTP 422)
- a `QuantityOrdered` is not a positive integer: `bad QuantityOrdered for '<Name>': <value>` (HTTP 400)

**Decision for the build (2026-12-01):** quantity must be positive, and `CreatedOn` defaults to today, on every path (REST too).

version: 1.0
created: 2026-12-01
created_by: claude-opus-5-5
"""
from datetime import date
from logic_bank.logic_bank import Rule
from logic_bank.exec_row_logic.logic_row import LogicRow
from database import models


def _created_on_default(row: models.Order, old_row: models.Order, logic_row: LogicRow):
    """Order event: on insert, sets CreatedOn to today when the caller gave none (decision: every path, not only B2B)."""
    if logic_row.is_inserted() and row.CreatedOn is None:
        row.CreatedOn = date.today()


def _publish_order_b2b_blob(row: models.OrderB2bMessage, old_row, logic_row: LogicRow):
    """OrderB2bMessage event: publishes the raw partner message to order_b2b_processed after Tx 1 is flushed, so
    Consumer 2 maps it in a clean Tx 2 (2-message pattern); skipped when the blob is already processed (debug, POST)."""
    if not logic_row.is_inserted() or not row.payload:
        return
    if row.is_processed:
        logic_row.log(f"order_b2b bridge: blob {row.id} already processed (POST or debug path) - no publish")
        return
    import integration.kafka.kafka_producer as kafka_producer
    if not kafka_producer.kafka_available():
        logic_row.log("order_b2b bridge: Kafka not configured or broker not reachable - no publish")
        return
    kafka_producer.producer.produce(topic='order_b2b_processed', key=str(row.id), value=row.payload.encode('utf-8'))
    kafka_producer.producer.flush(timeout=10)


def declare_logic():
    Rule.early_row_event(on_class=models.Order, calling=_created_on_default, name="created_on_default")  # R9, decision
    Rule.constraint(validate=models.Item, as_condition=lambda row: row.quantity is not None and row.quantity > 0,
                    error_msg="bad quantity: {row.quantity} (must be positive)", name="quantity_positive")  # R10, decision
    Rule.after_flush_row_event(on_class=models.OrderB2bMessage, calling=_publish_order_b2b_blob, name="b2b_bridge")  # R9
