"""
Feature: Authority Response

**R18. Response.** Each response from the authority (`message_formats/authority_response_in.json`) is stored, and moves
the declaration: ACK to ACKD, REJ to REJD, HLD to HELD, REL to RELS. A release also sets the release date to the
response time. A response that is not an allowed transition (R8) is kept, the status does not change, and the activity
says it was ignored.

Kafka subscribe authority_response: the customs authority's responses, 2-message design (eai_subscribe.md).

Basic Design:
  1. integration/kafka/kafka_subscribe_discovery/authority_response.py  - authority_response
       reads message, inserts raw payload into AuthorityResponseMsg blob (Tx 1)
  2. logic/logic_discovery/declaration_lifecycle/authority_response.py
       insert -> publishes payload to topic: authority_response_processed
  3. integration/kafka/kafka_subscribe_discovery/authority_response.py  - authority_response_processed
       parses payload -> AUTHRESPONSE row (LogicBank rules apply the response to the declaration) (Tx 2)
  4. api/api_discovery/authority_response_kafka_consume_debug.py
       /consume_debug/authority_response bypasses Kafka, calls the same parse function directly

Creating prompt: implement requirements customs_desk_modernization/declaration_lifecycle (R18).

Debug (no Kafka): curl "http://localhost:5656/consume_debug/authority_response?file=docs/sample_data/sample_authority_response.json&mode=simulated"
Tests: test/api_logic_server_behave/features/ (Authority Response); test publisher: test/send_authority_response.py

Kafka: set KAFKA_SERVER = localhost:9092 and KAFKA_CONSUMER_GROUP = customs_desk-group1 in config/default.env;
reset topics and log between runs: bash integration/kafka/authority_response_reset.sh
"""
import logging
import datetime
import safrs
from database import models
from integration.system.EaiSubscribeMapper import resolve_lookups, record_error_text

logger = logging.getLogger('integration.kafka')

AUTHORITY_RESPONSE_PARENT_LOOKUPS = []   # declOid is the declaration's key: no lookup needed


def process_authority_response_payload(payload: str, session, blob_id: int = None):
    """Kafka subscribe authority_response: parse the payload, persist the AUTHRESPONSE row (its rules apply it to the
    declaration), mark the blob processed. Called by Consumer 2 and by /consume_debug (blob_id None: blob created here)."""
    from integration.AuthorityResponseMapper import parse
    response_row, detail_rows = parse(payload)
    if detail_rows and not hasattr(detail_rows[0], '__tablename__'):
        raise TypeError("parse() must return list[model_instance] - check AuthorityResponseMapper.parse()")
    session.add(response_row)
    if blob_id:
        blob = session.get(models.AuthorityResponseMsg, blob_id)
        if blob:
            blob.is_processed = True
    else:
        blob = models.AuthorityResponseMsg(payload=payload, is_processed=True, received_at=datetime.datetime.now())
        session.add(blob)
    session.commit()
    return response_row, blob


def register(bus):
    """Kafka subscribe authority_response: called by kafka_subscribe_discovery/auto_discovery.py before bus.run()."""

    @bus.handle('authority_response')
    def authority_response(msg, safrs_api):
        """Kafka subscribe authority_response, Consumer 1: save the blob, commit; the bridge publishes it on."""
        with safrs_api.app.app_context():
            session = safrs.DB.session
            blob = models.AuthorityResponseMsg(payload=msg.value().decode('utf-8'), is_processed=False,
                                               received_at=datetime.datetime.now())
            session.add(blob)
            session.commit()

    @bus.handle('authority_response_processed')
    def authority_response_processed(msg, safrs_api):
        """Kafka subscribe authority_response, Consumer 2: parse and persist the response, mark the blob processed (Tx 2)."""
        with safrs_api.app.app_context():
            session = safrs.DB.session
            blob_id = int(msg.key().decode('utf-8')) if msg.key() else None
            try:
                process_authority_response_payload(msg.value().decode('utf-8'), session, blob_id=blob_id)
            except Exception as e:
                logger.exception(f"authority_response_processed error (blob_id={blob_id})")
                if blob_id:
                    try:
                        record_error_text(models.AuthorityResponseMsg, blob_id, str(e))
                    except Exception:
                        logger.exception(f"could not record error_text for blob_id={blob_id}")
