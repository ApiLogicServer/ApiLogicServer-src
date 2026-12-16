"""
Feature: Authority Response

**R18. Response.** Each response from the authority (`message_formats/authority_response_in.json`) is stored, and moves
the declaration: ACK to ACKD, REJ to REJD, HLD to HELD, REL to RELS. A release also sets the release date to the
response time. A response that is not an allowed transition (R8) is kept, the status does not change, and the activity
says it was ignored.

Basic Design:
  1. integration/kafka/kafka_subscribe_discovery/authority_response_in.py  - authority_response_in
       reads the message, inserts the raw payload into AuthorityResponseMsg (Tx 1)
  2. logic/logic_discovery/declaration_lifecycle/authority_response_consume.py
       insert -> publishes the payload to topic authority_response_in_processed
  3. integration/kafka/kafka_subscribe_discovery/authority_response_in.py  - authority_response_in_processed
       parses the payload -> AUTH_RESPONSE row (Tx 2); its event (authority_response.py) requests the action
  4. api/api_discovery/authority_response_in_kafka_consume_debug.py
       /consume_debug/authority_response_in bypasses Kafka, calls the same parse function directly

Live Kafka: KAFKA_SERVER and KAFKA_CONSUMER_GROUP in config/default.env; reset the topics first:
    bash integration/kafka/authority_response_in_reset.sh
"""
import json
import logging
import safrs
from database import models
from integration.system.EaiSubscribeMapper import record_error_text

logger = logging.getLogger('integration.kafka')


def process_authority_response_payload(payload: str, session, blob_id: int = None):
    """Kafka subscribe authority_response_in: parse the payload, store the AUTH_RESPONSE row (its event applies it),
    mark the blob processed; one transaction. Called by Consumer 2 and by /consume_debug (blob_id None: blob created here)."""
    from integration.AuthorityResponseMapper import parse
    response_row, _ = parse(payload)
    session.add(response_row)
    if blob_id:
        blob = session.get(models.AuthorityResponseMsg, blob_id)
        if blob:
            blob.is_processed = True
    else:
        blob = models.AuthorityResponseMsg(payload=payload, is_processed=True)
        session.add(blob)
    session.commit()
    return response_row, blob


def register(bus):
    """Kafka subscribe authority_response_in: registers Consumer 1 (blob) and Consumer 2 (parse)."""

    @bus.handle('authority_response_in')
    def authority_response_in(msg, safrs_api):
        """Kafka subscribe authority_response_in, Consumer 1: save the blob, commit; its event publishes to _processed."""
        with safrs_api.app.app_context():
            session = safrs.DB.session
            blob = models.AuthorityResponseMsg(payload=msg.value().decode('utf-8'), is_processed=False)
            session.add(blob)
            session.commit()

    @bus.handle('authority_response_in_processed')
    def authority_response_in_processed(msg, safrs_api):
        """Kafka subscribe authority_response_in, Consumer 2: parse and store the response, mark the blob processed (Tx 2)."""
        with safrs_api.app.app_context():
            session = safrs.DB.session
            blob_id = int(msg.key().decode('utf-8')) if msg.key() else None
            try:
                process_authority_response_payload(msg.value().decode('utf-8'), session, blob_id=blob_id)
            except Exception as e:
                logger.exception(f"authority_response_in_processed error (blob_id={blob_id})")
                if blob_id:
                    try:
                        record_error_text(models.AuthorityResponseMsg, blob_id, str(e))
                    except Exception:
                        logger.exception(f"could not record error_text for blob_id={blob_id}")
