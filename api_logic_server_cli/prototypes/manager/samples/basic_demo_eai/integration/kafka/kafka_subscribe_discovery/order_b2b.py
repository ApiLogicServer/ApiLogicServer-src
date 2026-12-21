"""
Feature: Kafka Subscribe Order Integration

  Scenario: Accept inbound orders from sales channel
    Given an inbound order message in JSON format (message_formats/order_b2b.json)
    When the message is received from Kafka topic order_b2b
    Then map Account to Customer by name
    And map Items.Name to Product by name
    And map Items.QuantityOrdered to Item.quantity

Kafka subscribe order_b2b: inbound orders from the sales channel, in the 2-message design.

Basic Design:
  1. integration/kafka/kafka_subscribe_discovery/order_b2b.py  - order_b2b
       reads the message, inserts the raw payload into the OrderB2bMessage blob (Tx 1)
  2. logic/logic_discovery/order_b2b_consume.py
       insert -> publishes the payload to topic order_b2b_processed
  3. integration/kafka/kafka_subscribe_discovery/order_b2b.py  - order_b2b_processed
       parses the payload -> Order and Items (lookups + LogicBank rules) (Tx 2)
  4. api/api_discovery/order_b2b_kafka_consume_debug.py
       /consume_debug/order_b2b: live through Kafka, or simulated (calls process_order_b2b_payload directly)

Creating prompt: docs/requirements/demo_eai/requirements.md, section 3 (Kafka Subscribe).

Test without Kafka:
    curl "http://localhost:5656/consume_debug/order_b2b?file=docs/requirements/demo_eai/message_formats/order_b2b.json&mode=simulated"

Enable Kafka (config/default.env), then restart the server:
    KAFKA_SERVER = localhost:9092
    KAFKA_CONSUMER_GROUP = demo_eai-group1
Reset the topics and the log between runs:  bash integration/kafka/order_b2b_reset.sh
Send a message without the server's debug endpoint:  python test/send_order_b2b.py
"""
import json
import logging
import safrs
from database import models
from integration.system.EaiSubscribeMapper import resolve_lookups, record_error_text

logger = logging.getLogger('integration.kafka')

ORDER_B2B_PARENT_LOOKUPS = [(models.Customer, models.Customer.name, 'Account', 'customer_id')]
ORDER_B2B_CHILD_LOOKUPS  = [(models.Product, models.Product.name, 'Name', 'product_id')]
ORDER_B2B_CHILD_KEY = 'Items'


def process_order_b2b_payload(payload: str, session, blob_id: int = None):
    """
    Kafka subscribe order_b2b: parse the payload, resolve lookups, persist the Order and Items, mark the blob processed.
    Called by Consumer 2 (Kafka) and by /consume_debug (simulated).

    blob_id=None (simulated): the blob is created here, already processed, in the same Tx.
    blob_id set  (Kafka): the existing blob is read and is_processed set to True.
    """
    from integration.OrderB2BMessageMapper import parse
    raw = json.loads(payload)
    parent_row, detail_rows = parse(payload)
    if detail_rows and not hasattr(detail_rows[0], '__tablename__'):
        raise TypeError(f"parse() must return list[model_instance]; got {type(detail_rows[0]).__name__} - check OrderB2BMessageMapper.parse()")
    resolve_lookups(parent_row, raw, ORDER_B2B_PARENT_LOOKUPS, session)
    for child_row, child_src in zip(detail_rows, raw.get(ORDER_B2B_CHILD_KEY, [])):
        resolve_lookups(child_row, child_src, ORDER_B2B_CHILD_LOOKUPS, session)
        parent_row.ItemList.append(child_row)
    session.add(parent_row)
    if blob_id:
        blob = session.get(models.OrderB2bMessage, blob_id)
        if blob:
            blob.is_processed = True
    else:
        blob = models.OrderB2bMessage(payload=payload, is_processed=True)
        session.add(blob)
    session.commit()
    return parent_row, blob


def register(bus):
    """Kafka subscribe order_b2b: called by kafka_subscribe_discovery/auto_discovery.py before bus.run()."""

    @bus.handle('order_b2b')
    def order_b2b(msg, safrs_api):
        """Kafka subscribe order_b2b (Consumer 1): saves the blob and commits; the bridge publishes to order_b2b_processed."""
        with safrs_api.app.app_context():
            session = safrs.DB.session
            blob = models.OrderB2bMessage(payload=msg.value().decode('utf-8'), is_processed=False)
            session.add(blob)
            session.commit()

    @bus.handle('order_b2b_processed')
    def order_b2b_processed(msg, safrs_api):
        """Kafka subscribe order_b2b_processed (Consumer 2): parses and persists the Order, marks the blob processed (Tx 2)."""
        with safrs_api.app.app_context():
            session = safrs.DB.session
            blob_id = int(msg.key().decode('utf-8')) if msg.key() else None
            try:
                process_order_b2b_payload(msg.value().decode('utf-8'), session, blob_id=blob_id)
            except Exception as e:
                logger.exception(f"order_b2b_processed parse error (blob_id={blob_id})")
                if blob_id:
                    try:
                        record_error_text(models.OrderB2bMessage, blob_id, str(e))
                    except Exception:
                        logger.exception(f"could not record error_text for blob_id={blob_id}")
