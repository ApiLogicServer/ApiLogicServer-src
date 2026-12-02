"""
Feature: Shipping Message

**R8. Publish shipped orders.** When an order's `date_shipped` is set (changed to a non-null value, or the order is inserted already shipped), the order is published to Kafka topic `order_shipping`, once the transaction commits (not if it rolls back). Message: `message_formats/order_shipping.json`: `order_id`, `order_date` (`CreatedOn`, as text), `customer_name`, `total` (`amount_total`), and `items` (each item's `quantity`, `product_name`, `unit_price`, in item id order).

- With no broker configured (`KAFKA_SERVER` unset), the message is recorded but not sent ("simulated" mode), and `GET /kafka_log` lists what was published.
- A failed delivery is logged, not raised: the order stays shipped.
"""
import json
import logging
from datetime import datetime, timezone
from integration.system.EaiPublishMapper import serialize_row

logger = logging.getLogger('integration.kafka')

TOPIC = "order_shipping"

SAMPLE = {
    "order_id": 2,
    "order_date": "2023-02-22",
    "customer_name": "Alice",
    "total": 90.0,
    "items": [{"quantity": 1, "product_name": "Widget", "unit_price": 90.0}],
}

FIELD_EXCEPTIONS = {
    "order_id": "id",
    "order_date": "CreatedOn",
    "customer_name": "customer.name",
    "total": "amount_total",
    "product_name": "product.name",
}

KAFKA_LOG: list = []
"""Messages published since server start, listed by GET /kafka_log (in memory). "mode" says whether each was sent
to the broker (live) or only recorded (simulated: no broker configured or answering)."""


def row_to_dict(row) -> dict:
    """Order mapper: the Order as the order_shipping message, items in item id order."""
    header = {k: v for k, v in SAMPLE.items() if k != "items"}
    message = serialize_row(row, sample=header, exceptions=FIELD_EXCEPTIONS)
    item_sample = SAMPLE["items"][0]
    message["items"] = [serialize_row(item, sample=item_sample, exceptions=FIELD_EXCEPTIONS)
                        for item in sorted(row.ItemList, key=lambda i: i.id or 0)]
    return message


def publish(logic_row) -> dict:
    """Order publish: sends the message live when a broker answers, else only records it (simulated); either way it is
    listed in KAFKA_LOG.
    A failed delivery is logged, not raised, so the order stays shipped."""
    import integration.kafka.kafka_producer as kafka_producer
    message = row_to_dict(logic_row.row)
    key = str(logic_row.row.id)
    if kafka_producer.producer is not None and kafka_producer.kafka_available():
        try:
            kafka_producer.producer.produce(topic=TOPIC, key=key, value=json.dumps(message))
            outstanding = kafka_producer.producer.flush(timeout=10)
            if outstanding > 0:
                kafka_producer.mark_unavailable()
                logger.error(f"order_shipping: message for order {key} NOT delivered")
            mode = "live"
            logic_row.log(f"order_shipping: published order {key} (live)")
        except Exception as e:     # a failed delivery is logged, not raised
            mode = "live (delivery failed)"
            logger.error(f"order_shipping: delivery failed for order {key}: {e}")
    else:
        mode = "simulated"
        logic_row.log(f"order_shipping: recorded order {key} (simulated: Kafka not configured or not reachable)")
    KAFKA_LOG.append({"topic": TOPIC, "key": key, "mode": mode, "message": message,
                      "published_at": datetime.now(timezone.utc).isoformat()})
    return message
