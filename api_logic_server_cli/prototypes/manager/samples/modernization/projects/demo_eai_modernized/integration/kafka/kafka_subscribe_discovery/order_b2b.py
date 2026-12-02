"""
Feature: B2B Order Intake

**R9. Orders arrive as partner messages.** A partner order (`message_formats/order_b2b.json`) arrives on Kafka topic `order_b2b`, or by `POST /OrderB2B` (JSON body), and becomes one order with its items.

**R11. The consumer survives bad messages.** A message the consumer cannot process is logged (`message on <topic> rejected: <error>`) and skipped; the consumer keeps running. Consumer group `demo_eai_native`, reading from the earliest offset, auto-commit.

Kafka subscribe order_b2b. Basic Design (2-message pattern, docs/training/eai_subscribe.md):
  1. integration/kafka/kafka_subscribe_discovery/order_b2b.py  - order_b2b
       reads the message, inserts the raw payload into OrderB2bMessage (Tx 1)
  2. logic/logic_discovery/order_entry/b2b_order_intake.py
       insert -> publishes the payload to topic order_b2b_processed
  3. integration/kafka/kafka_subscribe_discovery/order_b2b.py  - order_b2b_processed
       maps the payload to an Order and Items (integration/OrderB2BMapper.py); rules run (Tx 2)
  4. api/api_discovery/order_b2b_kafka_consume_debug.py
       /consume_debug/order_b2b: sends the sample live, or runs step 3 directly (simulated)

Enable Kafka: KAFKA_SERVER and KAFKA_CONSUMER_GROUP in config/default.env; reset topics with
bash integration/kafka/order_b2b_reset.sh (server stopped) or curl -X POST localhost:5656/consume_debug/order_b2b/reset.
"""
import json
import logging
from datetime import datetime, timezone
import safrs
from database import models
from integration.system.EaiSubscribeMapper import record_error_text

logger = logging.getLogger('integration.kafka')


def process_order_b2b_payload(payload: str, session, blob_id: int = None):
    """Kafka subscribe order_b2b: maps the payload to an Order with Items, saves it with the blob marked processed
    (one transaction). blob_id None (debug path, POST): the blob is created here, already processed."""
    from integration.OrderB2BMapper import dict_to_order
    order = dict_to_order(json.loads(payload), session)
    session.add(order)
    if blob_id:
        blob = session.get(models.OrderB2bMessage, blob_id)
        if blob:
            blob.is_processed = True
    else:
        blob = models.OrderB2bMessage(payload=payload, is_processed=True, received_at=datetime.now(timezone.utc))
        session.add(blob)
    session.commit()
    return order, blob


def register(bus):
    """Kafka subscribe order_b2b: wires Consumer 1 (order_b2b) and Consumer 2 (order_b2b_processed)."""

    @bus.handle('order_b2b')
    def order_b2b(msg, safrs_api):
        """Kafka subscribe order_b2b: Consumer 1 saves the raw message (Tx 1); the bridge publishes it to order_b2b_processed."""
        with safrs_api.app.app_context():
            session = safrs.DB.session
            blob = models.OrderB2bMessage(payload=msg.value().decode('utf-8'), is_processed=False,
                                          received_at=datetime.now(timezone.utc))
            session.add(blob)
            session.commit()

    @bus.handle('order_b2b_processed')
    def order_b2b_processed(msg, safrs_api):
        """Kafka subscribe order_b2b_processed: Consumer 2 maps and saves the order (Tx 2); a rejected message is logged,
        recorded on its blob (error_text) and skipped (R11)."""
        with safrs_api.app.app_context():
            session = safrs.DB.session
            blob_id = int(msg.key().decode('utf-8')) if msg.key() else None
            try:
                process_order_b2b_payload(msg.value().decode('utf-8'), session, blob_id=blob_id)
            except Exception as e:
                logger.error(f"message on order_b2b rejected: {e}")
                if blob_id:
                    try:
                        record_error_text(models.OrderB2bMessage, blob_id, str(e))
                    except Exception:   # never let error-recording end the consumer
                        logger.exception(f"could not record error_text for blob_id={blob_id}")
