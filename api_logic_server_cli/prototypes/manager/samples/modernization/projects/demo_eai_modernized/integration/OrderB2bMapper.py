"""
Feature: B2B Order Intake

**R9. Orders arrive as partner messages.** A partner order (`message_formats/order_b2b.json`) arrives on Kafka topic `order_b2b`, or by `POST /OrderB2B` (JSON body), and becomes one order with its items:
- `Account` → the order's customer, found by `name`
- `Notes` → `notes`
- `CreatedOn` = today's date
- each entry of `Items`: `Name` → the item's product, found by `name`; `QuantityOrdered` → `quantity`

**R10. B2B message validation.** The whole message is rejected (nothing saved) when:
- the customer is unknown: `unknown customer: '<Account>'` (HTTP 422)
- `Items` is missing or empty: `order has no Items` (HTTP 400)
- a product is unknown: `unknown product: '<Name>'` (HTTP 422)
- a `QuantityOrdered` is not a positive integer: `bad QuantityOrdered for '<Name>': <value>` (HTTP 400)

Order B2B mapper: maps a partner order (dict) to an Order with its Items. Used by every intake path: POST /OrderB2B,
the Kafka consumer (topic order_b2b) and /consume_debug/order_b2b.
"""
from datetime import date
from database import models


class B2BRejected(ValueError):
    """A partner message rejected by R10; status is the HTTP status for the POST path (400 or 422)."""
    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.status = status


def _first_by_name(session, model, name):
    """Lookup: the first row of model whose name matches (names are not unique: legacy picks the first match)."""
    return session.query(model).filter(model.name == name).order_by(model.id).first()


def dict_to_order(data: dict, session) -> models.Order:
    """Order mapper: validates the partner order (R10) and returns a new Order with its Items attached (not yet added
    to the session). Prices, totals, balance and the credit check follow from the rules when it is saved."""
    if not isinstance(data, dict):
        raise B2BRejected("order message is not a JSON object", 400)
    account = data.get("Account")
    customer = _first_by_name(session, models.Customer, account)
    if customer is None:
        raise B2BRejected(f"unknown customer: '{account}'", 422)
    items = data.get("Items")
    if not items:
        raise B2BRejected("order has no Items", 400)
    order = models.Order(customer_id=customer.id, notes=data.get("Notes"), CreatedOn=date.today())
    for each in items:
        name = each.get("Name")
        product = _first_by_name(session, models.Product, name)
        if product is None:
            raise B2BRejected(f"unknown product: '{name}'", 422)
        qty = each.get("QuantityOrdered")
        if isinstance(qty, bool) or not isinstance(qty, int) or qty <= 0:
            raise B2BRejected(f"bad QuantityOrdered for '{name}': {qty}", 400)
        order.ItemList.append(models.Item(product_id=product.id, quantity=qty))
    return order
