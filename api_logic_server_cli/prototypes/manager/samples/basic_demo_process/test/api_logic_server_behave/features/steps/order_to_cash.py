"""
Steps for the Order to Cash features (check_credit, order_fulfillment, order_approval, app_integration).

Every scenario creates its own Customer (as admin: guard 11) and Orders, so the tests are repeatable. Users log in by
name (password p): sam (sales), joe and ann (sales managers), pat (sales director), wes and kim (warehouse), admin.
"""
import json
from datetime import datetime, timedelta, date
import requests
from behave import given, when, then, step
import test_utils

HOST = "http://localhost:5656"
API = HOST + "/api"
_tokens = {}
TASKS = {"approval": "SysTaskOrderApproval", "fulfillment": "SysTaskOrderFulfillment"}


def headers(user: str) -> dict:
    if user not in _tokens:
        _tokens[user] = test_utils.login(user)
    return {**_tokens[user], "Content-Type": "application/vnd.api+json"}


def get(path: str, user: str = "admin") -> dict:
    r = requests.get(API + path, headers=headers(user))
    assert r.status_code == 200, f"GET {path}: {r.status_code} {r.text}"
    return r.json()


def attrs(resource: str, id) -> dict:
    return get(f"/{resource}/{id}/")["data"]["attributes"]


def post(context, user, resource, attributes):
    context.response = requests.post(f"{API}/{resource}/", headers=headers(user),
                                     json={"data": {"type": resource, "attributes": attributes}})
    return context.response


def patch(context, user, resource, id, attributes):
    context.response = requests.patch(f"{API}/{resource}/{id}/", headers=headers(user),
                                      json={"data": {"type": resource, "id": str(id), "attributes": attributes}})
    return context.response


def action(context, user, resource, id, method):
    context.response = requests.post(f"{API}/{resource}/{id}/{method}", headers=headers(user),
                                     json={"meta": {"method": method, "args": {}}})
    return context.response


def product_id(name: str) -> int:
    for each in get("/Product/?page[limit]=100")["data"]:
        if each["attributes"]["name"] == name:
            return int(each["id"])
    raise AssertionError(f"no Product named {name}")


def task_id(context, kind: str) -> int:
    rows = get(f"/{TASKS[kind]}/?filter[order_id]={context.order_id}&sort=-id")["data"]
    assert rows, f"the Order has no {kind} task"
    return int(rows[0]["id"])


def task(context, kind: str) -> dict:
    return attrs(TASKS[kind], task_id(context, kind))


def new_customer(limit: int) -> int:
    name = f"Customer {datetime.now().strftime('%H%M%S%f')}"
    r = requests.post(f"{API}/Customer/", headers=headers("admin"),
                      json={"data": {"type": "Customer", "attributes": {"name": name, "credit_limit": limit, "balance": 0}}})
    assert r.status_code == 201, f"new Customer: {r.text}"
    return int(r.json()["data"]["id"])


def add_item(context, user, qty, product):
    r = post(context, user, "Item", {"order_id": context.order_id, "product_id": product_id(product), "quantity": qty})
    if r.status_code == 201:
        context.item_id = int(r.json()["data"]["id"])
    return r


def new_order(context, user, customer_id) -> int:
    r = post(context, user, "Order", {"customer_id": customer_id, "notes": "behave test"})
    assert r.status_code == 201, f"new Order: {r.text}"
    return int(r.json()["data"]["id"])


# ---------------------------------------------------------------- Given / setup

@given('the Order to Cash process')
def step_impl(context):
    scenario_name = context.scenario.name
    test_utils.prt(f'\n\n\n{scenario_name}\n', scenario_name)
    context.response = None


@given('a second new Customer with credit limit {limit:d}')
def step_impl(context, limit):
    context.customer2_id = new_customer(limit)


@given('a new Customer with credit limit {limit:d}')
def step_impl(context, limit):
    context.customer_id = new_customer(limit)


@step('{user} places an empty Order')
def step_impl(context, user):
    context.order_id = new_order(context, user, context.customer_id)


@step('{user} places an Order of {qty:d} {product}')
def step_impl(context, user, qty, product):
    context.order_id = new_order(context, user, context.customer_id)
    add_item(context, user, qty, product)


@step('{user} adds {qty:d} {product} to the Order')
def step_impl(context, user, qty, product):
    add_item(context, user, qty, product)


@step('{user} submits the Order')
def step_impl(context, user):
    action(context, user, "Order", context.order_id, "submit")


@step('{user} presses {method} on the Order')
def step_impl(context, user, method):
    action(context, user, "Order", context.order_id, method)


@step('{user} presses {method} on the {kind} task')
def step_impl(context, user, method, kind):
    action(context, user, TASKS[kind], task_id(context, kind), method)


@step('{user} cannot claim the approval task')
def step_impl(context, user):
    r = action(context, user, TASKS["approval"], task_id(context, "approval"), "claim")
    assert r.status_code >= 400, f"{user} could claim: {r.text}"


@step('{user} sets the {kind} task {attr} to "{value}"')
def step_impl(context, user, kind, attr, value):
    patch(context, user, TASKS[kind], task_id(context, kind), {attr: value})


@step('{user} sets the Order {attr} to "{value}"')
def step_impl(context, user, attr, value):
    patch(context, user, "Order", context.order_id, {attr: value})


@step('{user} posts an {kind} task for the Order')
def step_impl(context, user, kind):
    post(context, user, TASKS[kind], {"order_id": context.order_id})


@step('{user} posts a {kind} task for the Order')
def step_impl(context, user, kind):
    post(context, user, TASKS[kind], {"order_id": context.order_id})


@step('{user} changes the Item quantity to {qty:d}')
def step_impl(context, user, qty):
    patch(context, user, "Item", context.item_id, {"quantity": qty})


@step('{user} swaps the Item for {qty:d} {product}')
def step_impl(context, user, qty, product):
    patch(context, user, "Item", context.item_id, {"product_id": product_id(product), "quantity": qty})


@step('{user} changes the Item unit_price to {price:d}')
def step_impl(context, user, price):
    patch(context, user, "Item", context.item_id, {"unit_price": price})


@step('{user} changes the Item product to {product}')
def step_impl(context, user, product):
    patch(context, user, "Item", context.item_id, {"product_id": product_id(product)})


@step('{user} deletes the Item')
def step_impl(context, user):
    context.response = requests.delete(f"{API}/Item/{context.item_id}/", headers=headers(user))


@step('{user} deletes the Order')
def step_impl(context, user):
    context.response = requests.delete(f"{API}/Order/{context.order_id}/", headers=headers(user))


@step('{user} moves the Order to the second Customer')
def step_impl(context, user):
    patch(context, user, "Order", context.order_id, {"customer_id": context.customer2_id})


@step('{user} moves the Item to a new Order')
def step_impl(context, user):
    context.new_order_id = new_order(context, user, context.customer_id)
    patch(context, user, "Item", context.item_id, {"order_id": context.new_order_id})


@step('the approval deadline passes')
def step_impl(context):
    """ the timer debug service: back-dates this task's respond_by, and runs the escalation timer on it alone """
    context.approval_id = task_id(context, "approval")
    context.response = requests.post(f"{HOST}/timers/debug/approval_escalation?key={context.approval_id}", headers=headers("admin"))
    assert context.response.status_code == 200, f"timer: {context.response.text}"


@step('{user} sets the approval_threshold to {value:d}')
def step_impl(context, user, value):
    patch(context, user, "SysConfig", 1, {"approval_threshold": value})


@step('{user} sets the condition of the submit transition to "{value}"')
def step_impl(context, user, value):
    rows = get("/SysOrderTransition/?filter[action]=submit&page[limit]=10")["data"]
    patch(context, user, "SysOrderTransition", rows[0]["id"], {"condition": value})


@step('{user} sets the Customer credit limit to {value:d}')
def step_impl(context, user, value):
    patch(context, user, "Customer", context.customer_id, {"credit_limit": value})


# ---------------------------------------------------------------- Then

@then('the request is accepted')
def step_impl(context):
    assert context.response.status_code < 300, f"refused: {context.response.status_code} {context.response.text}"


@then('the request is refused with "{text}"')
def step_impl(context, text):
    r = context.response
    assert r.status_code >= 400, f"expected a refusal, got {r.status_code} {r.text}"
    assert text.lower() in r.text.lower(), f'expected "{text}" in: {r.text}'


@then('the request is refused')
def step_impl(context):
    assert context.response.status_code >= 400, f"expected a refusal, got {context.response.text}"


@then('the second Customer balance is {n:d}')
def step_impl(context, n):
    assert float(attrs("Customer", context.customer2_id)["balance"]) == n


@then('the Customer balance is {n:d}')
def step_impl(context, n):
    balance = float(attrs("Customer", context.customer_id)["balance"])
    assert balance == n, f"balance {balance}, expected {n}"


@then('the new Order amount_total is {n:d}')
def step_impl(context, n):
    assert float(attrs("Order", context.new_order_id)["amount_total"]) == n


@then('the Order amount_total is {n:d}')
def step_impl(context, n):
    value = float(attrs("Order", context.order_id)["amount_total"])
    assert value == n, f"amount_total {value}, expected {n}"


@step('the Order item_count is {n:d}')
def step_impl(context, n):
    assert attrs("Order", context.order_id)["item_count"] == n


@then('the Order status is "{status}"')
def step_impl(context, status):
    value = attrs("Order", context.order_id)["order_status"]
    assert value == status, f"order_status {value}, expected {status}"


@then('the Order date_shipped is today')
def step_impl(context):
    assert attrs("Order", context.order_id)["date_shipped"] == str(date.today())


@then('the Item unit_price is {n:d}')
def step_impl(context, n):
    assert float(attrs("Item", context.item_id)["unit_price"]) == n


@then('the Item amount is {n:d}')
def step_impl(context, n):
    value = float(attrs("Item", context.item_id)["amount"])
    assert value == n, f"amount {value}, expected {n}"


@then('the Order has no {kind} task')
def step_impl(context, kind):
    assert not get(f"/{TASKS[kind]}/?filter[order_id]={context.order_id}")["data"], f"the Order has a {kind} task"


@step('the {kind} task is "{status}" for role "{role}"')
def step_impl(context, kind, status, role):
    t = task(context, kind)
    assert (t["task_status"], t["assigned_role"]) == (status, role), f"task {t['task_status']}, {t['assigned_role']}"


@then('the approval task respond_by is {days:d} days from now')
def step_impl(context, days):
    respond_by = datetime.fromisoformat(str(task(context, "approval")["respond_by"]).replace("T", " "))
    expected = datetime.now() + timedelta(days=days)
    assert abs((respond_by - expected).total_seconds()) < 3600, f"respond_by {respond_by}, expected about {expected}"


@step('the {kind} task {attr} is "{value}"')
def step_impl(context, kind, attr, value):
    actual = str(task(context, kind)[attr])
    assert actual == value, f"{attr} is {actual}, expected {value}"


@then('the timer cannot escalate the approval task again')
def step_impl(context):
    r = requests.post(f"{HOST}/timers/debug/approval_escalation?key={context.approval_id}", headers=headers("admin"))
    assert r.status_code == 409, f"second escalation: {r.status_code} {r.text}"


def shipped_messages(context) -> list:
    payload = json.dumps({"id": context.order_id})
    return get(f"/SysOutbox/?filter[topic]=order_shipped&filter[payload]={payload}")["data"]


@then('the order_shipped messages for the Order number {n:d}')
def step_impl(context, n):
    found = len(shipped_messages(context))
    assert found == n, f"{found} order_shipped messages for Order {context.order_id}, expected {n}"


@then('the order_shipped message is the Order id only')
def step_impl(context):
    message = shipped_messages(context)[0]["attributes"]
    assert json.loads(message["payload"]) == {"id": context.order_id}, message["payload"]
