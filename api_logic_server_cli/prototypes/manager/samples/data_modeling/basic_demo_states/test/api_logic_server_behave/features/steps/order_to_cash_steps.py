"""
Steps for the Order to Cash features: Check Credit, Order Fulfillment, Order Payment, App Integration.

Every scenario creates its own customer (and orders), so runs are repeatable.
Security is Keycloak: sam is a manager, s1 is a sales user (test_utils.login).
Steps use @step (not given/when/then) so any step can follow any keyword; specific patterns come before general ones.
"""
import re
import time
from pathlib import Path
import requests
from behave import step
import test_utils

API = "http://localhost:5656/api"
LOG_DIR = Path(__file__).parent.parent.parent / "logs" / "scenario_logic_logs"
_headers = {}
_products = {}


def headers(user: str = "sam") -> dict:
    """JSON:API headers with the user's token (cached per user)."""
    if user not in _headers:
        _headers[user] = {**test_utils.login(user), "Content-Type": "application/vnd.api+json"}
    return _headers[user]


def product_id(name: str) -> int:
    """Product id by name, from the sample data (Gadget 150, Widget 90, Green 109 and green)."""
    if not _products:
        r = requests.get(f"{API}/Product/?page[limit]=100", headers=headers())
        for each in r.json()["data"]:
            _products[each["attributes"]["name"]] = int(each["id"])
    return _products[name]


def post(context, resource: str, attributes: dict, user: str = "sam"):
    context.response = requests.post(f"{API}/{resource}/", headers=headers(user),
                                     json={"data": {"type": resource, "attributes": attributes}})
    return context.response


def patch(context, resource: str, id: int, attributes: dict, user: str = "sam"):
    context.response = requests.patch(f"{API}/{resource}/{id}/", headers=headers(user),
                                      json={"data": {"type": resource, "id": str(id), "attributes": attributes}})
    return context.response


def get(resource: str, id: int) -> dict:
    r = requests.get(f"{API}/{resource}/{id}/", headers=headers())
    assert r.status_code == 200, f"GET {resource}/{id} failed: {r.text[:200]}"
    return r.json()["data"]["attributes"]


def created_id(response) -> int:
    assert response.status_code < 300, f"insert failed: {response.status_code} {response.text[:300]}"
    return int(response.json()["data"]["id"])


def act(context, order_id: int, action: str, user: str = "sam"):
    """POST an Order action (the button): /api/Order/<id>/<action>."""
    context.response = requests.post(f"{API}/Order/{order_id}/{action}", headers=headers(user), json={"meta": {"args": {}}})
    return context.response


def log_file(context) -> Path:
    """The scenario's logic log (named by the scenario name, truncated by the server)."""
    found = sorted(LOG_DIR.glob(re.sub(r"[^A-Za-z0-9]", "_", context.scenario_name)[:25] + "*.log"))
    assert found, f"no logic log for {context.scenario_name} in {LOG_DIR}"
    return found[0]


def close(actual, expected) -> bool:
    return abs(float(actual or 0) - float(expected)) < 0.005


# ---------- setup ----------

@step('a new customer with credit limit {limit:d}')
def step_new_customer(context, limit):
    context.scenario_name = context.scenario.name
    test_utils.prt(f"\n\n{context.scenario.name} - starting\n", context.scenario.name)   # once per scenario: opens the logic log
    context.items = {}
    context.customer_id = created_id(post(context, "Customer", {"name": f"Test {time.time_ns()}", "credit_limit": limit, "balance": 0}))


@step('a second customer with credit limit {limit:d}')
def step_second_customer(context, limit):
    context.customer2_id = created_id(post(context, "Customer", {"name": f"Test2 {time.time_ns()}", "credit_limit": limit, "balance": 0}))


@step('a new order for the customer')
def step_new_order(context):
    context.order_id = created_id(post(context, "Order", {"customer_id": context.customer_id, "notes": "test"}))


@step('a second order for the customer')
def step_second_order(context):
    context.order2_id = created_id(post(context, "Order", {"customer_id": context.customer_id, "notes": "test 2"}))


@step('the order has {qty:d} {product}')
def step_add_item(context, qty, product):
    r = post(context, "Item", {"order_id": context.order_id, "product_id": product_id(product), "quantity": qty})
    if r.status_code < 300:
        context.items[product] = int(r.json()["data"]["id"])


# ---------- actions and changes ----------

@step('the order is submitted, invoiced, paid and shipped')
def step_full_cycle(context):
    for each in ("submit", "invoice", "pay", "ship"):
        r = act(context, context.order_id, each)
        assert r.status_code < 300, f"{each} failed: {r.text[:300]}"


@step('{user} performs {action} on the order')
def step_action(context, user, action):
    act(context, context.order_id, action, user)


@step('{user} sets the order {attribute} to {action}')
def step_action_by_patch(context, user, attribute, action):
    """The same action, sent as an attribute: PATCH /api/Order/<id> with {"fulfillment_action": "submit"}."""
    patch(context, "Order", context.order_id, {attribute: action}, user)


@step('the {product} quantity is changed to {qty:d}')
def step_change_qty(context, product, qty):
    patch(context, "Item", context.items[product], {"quantity": qty})


@step('the {product} item product is changed to {product2}')
def step_change_product(context, product, product2):
    patch(context, "Item", context.items[product], {"product_id": product_id(product2)})


@step('the {product} item is deleted')
def step_delete_item(context, product):
    # managers have no delete permission (security/declare_security.py); admin (role sa) does
    context.response = requests.delete(f"{API}/Item/{context.items[product]}/", headers=headers("admin"))


@step('the {product} item is moved to the second order')
def step_move_item(context, product):
    patch(context, "Item", context.items[product], {"order_id": context.order2_id})


@step('the order is moved to the second customer')
def step_move_order(context):
    patch(context, "Order", context.order_id, {"customer_id": context.customer2_id})


@step('the order notes are changed')
def step_change_notes(context):
    patch(context, "Order", context.order_id, {"notes": f"changed {time.time_ns()}"})


@step('the order fulfillment_status is set directly to {state}')
def step_set_state(context, state):
    patch(context, "Order", context.order_id, {"fulfillment_status": state})


@step('sam changes the {product} item {attr} to {value}')
def step_change_item_attr(context, product, attr, value):
    patch(context, "Item", context.items[product], {attr: float(value)})


# ---------- checks ----------

@step('the request succeeds')
def step_succeeds(context):
    r = context.response
    assert r.status_code < 300, f"expected success, got {r.status_code}: {r.text[:300]}"


@step('the request is rejected with "{message}"')
def step_rejected(context, message):
    r = context.response
    assert 400 <= r.status_code < 500, f"expected a 4xx rejection, got {r.status_code}"
    assert message in r.text, f"expected '{message}' in: {r.text[:300]}"


@step('the logic log contains "{text}"')
def step_log_contains(context, text):
    path = log_file(context)
    assert test_utils.does_file_contain(text, str(path)), f"'{text}' not in {path}"


@step('the logic log does not contain "{text}"')
def step_log_not_contains(context, text):
    path = log_file(context)
    assert not test_utils.does_file_contain(text, str(path)), f"'{text}' unexpectedly in {path}"


@step('the customer balance is {amount}')
def step_balance(context, amount):
    actual = get("Customer", context.customer_id)["balance"]
    assert close(actual, amount), f"customer balance {actual}, expected {amount}"


@step('the second customer balance is {amount}')
def step_balance2(context, amount):
    actual = get("Customer", context.customer2_id)["balance"]
    assert close(actual, amount), f"second customer balance {actual}, expected {amount}"


@step('the order {attr} is not set')
def step_order_not_set(context, attr):
    actual = get("Order", context.order_id)[attr]
    assert not actual, f"order {attr} is {actual}, expected not set"


@step('the order {attr} is remembered')
def step_order_remember(context, attr):
    context.remembered = get("Order", context.order_id)[attr]
    assert context.remembered, f"order {attr} is not set"


@step('the order {attr} is unchanged')
def step_order_unchanged(context, attr):
    actual = get("Order", context.order_id)[attr]
    assert actual == context.remembered, f"order {attr} changed from {context.remembered} to {actual}"


@step('the order {attr} is set')
def step_order_set(context, attr):
    actual = get("Order", context.order_id)[attr]
    assert actual, f"order {attr} is not set"


@step('the order {attr} is "{value}"')
def step_order_text(context, attr, value):
    actual = get("Order", context.order_id)[attr]
    assert actual == value, f"order {attr} is {actual}, expected {value}"


@step('the order {attr} is {value}')
def step_order_number(context, attr, value):
    actual = get("Order", context.order_id)[attr]
    assert close(actual, value), f"order {attr} is {actual}, expected {value}"


@step('the second order {attr} is {value}')
def step_order2_number(context, attr, value):
    actual = get("Order", context.order2_id)[attr]
    assert close(actual, value), f"second order {attr} is {actual}, expected {value}"


@step('the {product} item green is {value}')
def step_item_green(context, product, value):
    actual = get("Item", context.items[product])["green"]
    assert bool(actual) == (value == "true"), f"{product} item green is {actual}, expected {value}"


@step('the {product} item {attr} is {value}')
def step_item_number(context, product, attr, value):
    actual = get("Item", context.items[product])[attr]
    assert close(actual, value), f"{product} item {attr} is {actual}, expected {value}"
