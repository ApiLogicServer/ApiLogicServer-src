"""
Feature: Authority Response

**R18. Response.** Each response from the authority (`message_formats/authority_response_in.json`) is stored, and moves
the declaration: ACK to ACKD, REJ to REJD, HLD to HELD, REL to RELS. A release also sets the release date to the
response time. A response that is not an allowed transition (R8) is kept, the status does not change, and the activity
says it was ignored.

API service authority_response debug: test the authority_response subscribe pipeline by hand or from tests, with or
without a broker. Thin file: the engine is integration/system/EaiDebug.py.  Development only: no authentication, and the
reset is destructive.  Enabled by APILOGICPROJECT_CONSUME_DEBUG = true (config/default.env); false turns both off.

Send the sample message - live through Kafka when a broker is configured and answering, else simulated (no Kafka):

    curl "http://localhost:5656/consume_debug/authority_response?file=docs/sample_data/sample_authority_response.json"

Force a mode (live answers 409 if Kafka is not available):

    curl "http://localhost:5656/consume_debug/authority_response?file=docs/sample_data/sample_authority_response.json&mode=simulated"
    curl "http://localhost:5656/consume_debug/authority_response?file=docs/sample_data/sample_authority_response.json&mode=live"

Live is asynchronous (the reply is the broker's acknowledgement).  See the outcome in logs/als.log, or the blob table:

    curl "http://localhost:5656/api/AuthorityResponseMsg/?sort=-id&page%5Blimit%5D=1"

Purge the messages in topics authority_response and authority_response_processed:

    curl -X POST "http://localhost:5656/consume_debug/authority_response/reset"
"""
from integration.system.EaiDebug import register_consume_debug, register_queue_reset

SAMPLE_FILE = "docs/sample_data/sample_authority_response.json"


def _simulate(payload: str, session) -> dict:
    """API service authority_response debug: runs the live consumer's parse-and-save function directly (no Kafka)."""
    from integration.kafka.kafka_subscribe_discovery.authority_response import process_authority_response_payload
    response_row, blob = process_authority_response_payload(payload, session)
    return {"blob_id": blob.id, "RESP_OID": response_row.RESP_OID, "DECL_OID": response_row.DECL_OID}


def add_service(app, api, project_dir, swagger_host: str, PORT: str, method_decorators=[]):
    """API service authority_response debug: registers /consume_debug/authority_response and its reset."""
    register_consume_debug(app, topic="authority_response", simulate=_simulate, port=PORT, sample_file=SAMPLE_FILE,
                           outcome_hint="GET /api/AuthorityResponseMsg/?sort=-id&page[limit]=1 (is_processed, error_text)")
    register_queue_reset(app, name="authority_response", topics=["authority_response", "authority_response_processed"], port=PORT)
