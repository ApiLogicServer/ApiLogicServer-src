"""
Feature: B2B Order Intake

**R9. Orders arrive as partner messages.** A partner order (`message_formats/order_b2b.json`) arrives on Kafka topic `order_b2b`, or by `POST /OrderB2B` (JSON body), and becomes one order with its items.

**R10. B2B message validation.** The whole message is rejected (nothing saved) when:
- the customer is unknown: `unknown customer: '<Account>'` (HTTP 422)
- `Items` is missing or empty: `order has no Items` (HTTP 400)
- a product is unknown: `unknown product: '<Name>'` (HTTP 422)
- a `QuantityOrdered` is not a positive integer: `bad QuantityOrdered for '<Name>': <value>` (HTTP 400)

Feature: Shipping Message

- With no broker configured (`KAFKA_SERVER` unset), the message is recorded but not sent ("simulated" mode), and `GET /kafka_log` lists what was published.

Feature: Security

**R13. Authentication.** Every request needs a Keycloak bearer token (realm `kcals`, RS256, signature, issuer and expiry verified; audience not checked), else HTTP 401 (`missing bearer token` / `invalid token: ...`). Open without a token: `/health`, `/kafka_log`, `/consume_debug/*`.

API service OrderB2B: POST /OrderB2B takes the partner JSON body as is (the legacy path and format, kept for partners),
token required; GET /kafka_log lists the order_shipping messages recorded in simulated mode (open, as in the legacy).

    curl -X POST http://localhost:5656/OrderB2B -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \\
         -d @docs/requirements/order_entry/message_formats/order_b2b.json
    curl http://localhost:5656/kafka_log
"""
import logging
import safrs
from flask import request, jsonify
from api.system import api_utils

app_logger = logging.getLogger("api_logic_server_app")


def _authenticated() -> bool:
    """API service OrderB2B: True when security is off, or the request carries a valid token (Keycloak RS256)."""
    import config.config as config
    if not config.Config.SECURITY_ENABLED:
        return True
    from flask_jwt_extended import verify_jwt_in_request
    try:
        verify_jwt_in_request()
        return True
    except Exception as e:
        app_logger.info(f"OrderB2B: rejected, invalid token: {api_utils.safe_log(str(e))}")
        return False


def add_service(app, api, project_dir, swagger_host: str, PORT: str, method_decorators=[]):
    """API service OrderB2B: registers POST /OrderB2B and GET /kafka_log."""

    @app.route("/OrderB2B", methods=["POST"], endpoint="order_b2b_post")
    def order_b2b_post():
        """API service OrderB2B: maps the partner order to an Order with Items and saves it; the rules price it and
        check credit. Answers 201 with the order id, 400/422 for a rejected message (nothing saved)."""
        from integration.OrderB2BMapper import dict_to_order, B2BRejected
        if not _authenticated():
            return jsonify({"error": "missing or invalid bearer token"}), 401
        session = safrs.DB.session
        data = request.get_json(silent=True)
        try:
            app_logger.info(f"OrderB2B: order for account {api_utils.safe_log(str((data or {}).get('Account')))}")
            order = dict_to_order(data, session)
            session.add(order)
            session.commit()
            return jsonify({"message": "B2B Order created", "order_id": order.id,
                            "amount_total": float(order.amount_total or 0)}), 201
        except B2BRejected as e:
            session.rollback()
            return jsonify({"error": str(e)}), e.status
        except Exception as e:     # rule rejections (credit limit, quantity): the whole order is rolled back
            session.rollback()
            app_logger.info(f"OrderB2B: rejected: {api_utils.safe_log(str(e))}")
            return jsonify({"error": str(e)}), 400

    @app.route("/health", methods=["GET"], endpoint="order_entry_health")
    def health():
        """API service health: open liveness check (R13)."""
        return jsonify({"status": "ok"})

    @app.route("/kafka_log", methods=["GET"], endpoint="kafka_log")
    def kafka_log():
        """API service kafka_log: the order_shipping messages recorded since server start while no broker answered."""
        from integration.kafka.kafka_publish_discovery.order_shipping import KAFKA_LOG
        return jsonify(KAFKA_LOG)
