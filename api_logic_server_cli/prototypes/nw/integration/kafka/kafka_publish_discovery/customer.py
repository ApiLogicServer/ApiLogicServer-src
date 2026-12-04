"""
Kafka publish mapper for topic customer (by example).

The message shape is SAMPLE: edit it to change the message. Keys not listed in FIELD_EXCEPTIONS match a
column of the same name; a list is a child collection. Used by fn_customer_workflow in
logic/logic_discovery/integration.py, with kafka_producer.publish_kafka_message(..., mapper=customer).
"""
from integration.system.EaiPublishMapper import serialize_row

# The message shape, by example
SAMPLE = {
    "customer_id": "ALFKI",
    "company_name": "Alfreds Futterkiste",
    "Balance": 2102.00,
    "CreditLimit": 2300.00,
    "orders": [
        {"order_id": 10643, "AmountTotal": 1086.00, "ShippedDate": "2013-10-13"}
    ]
}

# sample key -> column / relationship
FIELD_EXCEPTIONS = {
    "customer_id": "Id",
    "company_name": "CompanyName",
    "orders": "OrderList",
    "order_id": "Id",
}


def row_to_dict(row):
    """Customer mapper: shapes a Customer and its Orders as the customer message (by example)."""
    return serialize_row(row, sample=SAMPLE, exceptions=FIELD_EXCEPTIONS)
