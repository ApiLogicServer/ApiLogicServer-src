"""
Feature: B2B Order Intake

**R12. Test without a broker.** `GET /consume_debug/<topic>?file=<path>` runs the same parse-and-save on a message read from a file under the project directory, and returns the new order's id.

API service order_b2b debug: test the order_b2b subscribe pipeline by hand or from tests, with or without a broker.
Thin file: the engine is integration/system/EaiDebug.py.  Development only: no authentication, and the reset is
destructive.  Enabled by APILOGICPROJECT_CONSUME_DEBUG = true (config/default.env); false turns both off (set false in prod).

Send the sample message - live through Kafka when a broker is configured and answering, else simulated (no Kafka):

    curl "http://localhost:5656/consume_debug/order_b2b?file=docs/requirements/order_entry/message_formats/order_b2b.json"

Force a mode (live answers 409 if Kafka is not available):

    curl "http://localhost:5656/consume_debug/order_b2b?file=docs/requirements/order_entry/message_formats/order_b2b.json&mode=simulated"
    curl "http://localhost:5656/consume_debug/order_b2b?file=docs/requirements/order_entry/message_formats/order_b2b.json&mode=live"

Live is asynchronous (the reply is the broker's acknowledgement).  See the outcome in logs/als.log, or the blob table
(Keycloak token: see test/api_logic_server_behave or devops/keycloak):

    curl "http://localhost:5656/api/OrderB2bMessage/?sort=-id&page%5Blimit%5D=1" -H "Authorization: Bearer $TOKEN"

Purge the messages in topics order_b2b and order_b2b_processed (the topics and consumers stay; nothing to do without a broker):

    curl -X POST "http://localhost:5656/consume_debug/order_b2b/reset"
"""
from integration.system.EaiDebug import register_consume_debug, register_queue_reset

SAMPLE_FILE = "docs/requirements/order_entry/message_formats/order_b2b.json"


def _simulate(payload: str, session) -> dict:
    """order_b2b debug: runs the live consumer's parse-and-save function directly (no Kafka); returns the new order's id."""
    from integration.kafka.kafka_subscribe_discovery.order_b2b import process_order_b2b_payload
    order, blob = process_order_b2b_payload(payload, session)
    return {"blob_id": blob.id, "order_id": order.id}


def add_service(app, api, project_dir, swagger_host: str, PORT: str, method_decorators=[]):
    """API service order_b2b debug: registers /consume_debug/order_b2b and its reset (only when debug is enabled)."""
    register_consume_debug(app, topic="order_b2b", simulate=_simulate, port=PORT, sample_file=SAMPLE_FILE,
                           outcome_hint="GET /api/OrderB2bMessage/?sort=-id&page[limit]=1 (is_processed, error_text)")
    register_queue_reset(app, name="order_b2b", topics=["order_b2b", "order_b2b_processed"], port=PORT)
