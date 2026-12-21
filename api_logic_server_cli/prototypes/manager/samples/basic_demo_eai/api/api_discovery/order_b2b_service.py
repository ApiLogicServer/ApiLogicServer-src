"""
Feature: B2B Order Integration

  Scenario: Accept order from external partner
    Given an inbound B2B order in partner format (message_formats/order_b2b.json)
    When the order is received via a Custom API endpoint named OrderB2B
    Then map Account to Customer by name
    And map Items.Name to Product by name
    And map Items.QuantityOrdered to Item.quantity
    And record each request, with its outcome, for the order flow dashboard
"""
from flask import request
from safrs import jsonapi_rpc
import safrs
import json
import logging
from api.system import api_utils
from database import models
from integration.row_dict_maps.OrderB2BMapper import OrderB2BMapper

app_logger = logging.getLogger("api_logic_server_app")


def add_service(app, api, project_dir, swagger_host: str, PORT: str, method_decorators = []):
    """API service OrderB2B: registers POST /api/OrderB2B/OrderB2B."""
    api.expose_object(OrderB2B)


class OrderB2B(safrs.JABase):
    """API service OrderB2B: accepts orders from external partners (partner format), recording each request."""

    @classmethod
    @jsonapi_rpc(http_methods=["POST"])
    def OrderB2B(self, *args, **kwargs):
        """ # yaml creates Swagger description
            args :
                data:
                    Account: "Alice"
                    Notes: "Rush order for Q4 promotion"
                    Items :
                    - Name: "Widget"
                      QuantityOrdered: 1
                    - Name: "Gadget"
                      QuantityOrdered: 2
            ---

        Creates an Order from a partner's order: Customer and Products are looked up by name, and the rules price it,
        total it, add it to the customer's balance and check the credit limit. Each request is recorded
        (OrderB2bRequest), with its outcome, for the order flow dashboard.
        """
        session = safrs.DB.session
        request_dict_data = request.json["meta"]["args"]["data"]

        # Tx 1: record the request first, so it is kept even if processing fails
        # TODO retention: OrderB2bRequest grows by a row per call, and stores partner payloads. Never delete rows the
        #   daily_flow totals count (a delete adjusts the totals, so history vanishes): to purge, clear payloads, keep rows.
        request_row = models.OrderB2bRequest(payload=json.dumps(request_dict_data), is_processed=False)
        session.add(request_row)
        session.commit()
        request_id = request_row.id

        try:
            app_logger.info(f"OrderB2B: Processing order for account: {api_utils.safe_log(request_dict_data.get('Account'))}")
            request_dict_data.setdefault("Notes", None)   # Notes is optional for partners; the mapper needs the key
            mapper_def = OrderB2BMapper()
            order = mapper_def.dict_to_row(row_dict=request_dict_data, session=session)
            session.add(order)
            session.refresh(request_row)       # read before changing it after the commit (old value for the counts)
            request_row.is_processed = True
            session.flush()                    # rules run; Order id assigned
            result = {
                "message": "B2B Order created successfully",
                "order_id": order.id,
                "customer": order.customer.name if order.customer else "Unknown",
                "items_count": len(order.ItemList),
                "request_id": request_id
            }
            session.commit()                   # Tx 2
            return result
        except Exception as e:
            app_logger.error(f"OrderB2B: Error creating order: {api_utils.safe_log(str(e))}")
            session.rollback()
            # record the outcome on the governed session, so the daily_flow rules count the rejection
            failed = session.get(models.OrderB2bRequest, request_id)
            if failed is not None:
                failed.error_text = str(e)
                session.commit()
            # raise, do NOT `return {...}, 400`: jsonapi_rpc wraps a returned tuple in HTTP 200
            raise safrs.ValidationError(f"Failed to create B2B order: {e}")
