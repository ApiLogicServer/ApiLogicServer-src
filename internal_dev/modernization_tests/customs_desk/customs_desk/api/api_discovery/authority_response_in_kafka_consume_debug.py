"""
Feature: Authority Response

**R18. Response.** Each response from the authority (`message_formats/authority_response_in.json`) is stored, and moves
the declaration: ACK to ACKD, REJ to REJD, HLD to HELD, REL to RELS. A release also sets the release date to the
response time. A response that is not an allowed transition (R8) is kept, the status does not change, and the activity
says it was ignored.

API service authority_response_in debug: test the authority_response_in subscribe pipeline by hand or from tests, with or
without a broker. Thin file: the engine is integration/system/EaiDebug.py.  Development only: no authentication, and the
reset is destructive.  Enabled by APILOGICPROJECT_CONSUME_DEBUG = true (config/default.env).

Send the sample message - live through Kafka when a broker is configured and answering, else simulated (no Kafka):

    curl "http://localhost:5656/consume_debug/authority_response_in?file=docs/sample_data/sample_authority_response_in.json"

Force a mode (live answers 409 if Kafka is not available):

    curl "http://localhost:5656/consume_debug/authority_response_in?file=docs/sample_data/sample_authority_response_in.json&mode=simulated"
    curl "http://localhost:5656/consume_debug/authority_response_in?file=docs/sample_data/sample_authority_response_in.json&mode=live"

Live is asynchronous.  See the outcome in logs/als.log, or the blob table:

    curl "http://localhost:5656/api/AuthorityResponseMsg/?sort=-id&page%5Blimit%5D=1"

Purge the messages in topics authority_response_in and authority_response_in_processed:

    curl -X POST "http://localhost:5656/consume_debug/authority_response_in/reset"
"""
from integration.system.EaiDebug import register_consume_debug, register_queue_reset

SAMPLE_FILE = "docs/sample_data/sample_authority_response_in.json"


def _simulate(payload: str, session) -> dict:
    """authority_response_in debug: runs the live consumer's parse-and-save function directly (no Kafka); returns the outcome."""
    from integration.kafka.kafka_subscribe_discovery.authority_response_in import process_authority_response_payload
    response_row, blob = process_authority_response_payload(payload, session)
    return {"blob_id": blob.id, "resp_oid": response_row.RESP_OID, "decl_oid": response_row.DECL_OID}


def add_service(app, api, project_dir, swagger_host: str, PORT: str, method_decorators=[]):
    """API service authority_response_in debug: registers /consume_debug/authority_response_in and its reset."""
    register_consume_debug(app, topic="authority_response_in", simulate=_simulate, port=PORT, sample_file=SAMPLE_FILE,
                           outcome_hint="GET /api/AuthorityResponseMsg/?sort=-id&page[limit]=1 (is_processed, error_text)")
    register_queue_reset(app, name="authority_response_in", topics=["authority_response_in", "authority_response_in_processed"], port=PORT)
