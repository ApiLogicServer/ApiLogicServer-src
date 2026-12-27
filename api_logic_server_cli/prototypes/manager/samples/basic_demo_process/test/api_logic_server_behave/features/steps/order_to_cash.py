"""
Steps for the Order to Cash features: Check Credit, Order Approval, Order Fulfillment, App Integration.

Each scenario creates its own Customer and Orders (repeatable). Users log in as themselves (SQL security, password p).
Buttons are the action methods: POST /api/<Class>/<id>/<action>. The escalation deadline is tested with the timer
debug service (POST /timers/debug/approval_escalation?key=<task id>): it back-dates that task and runs the timer on it.
"""
import re
import time
import datetime
from pathlib import Path
import requests
from behave import given, when, then
import test_utils

HOST = "http://localhost:5656"
API = f"{HOST}/api"
JSON = {"Content-Type": "application/vnd.api+json"}
PRODUCTS = {"Gadget": 1, "Widget": 2, "Thingamajig": 3, "Doodad": 4, "Green": 5, "Egyptian Cotton Sheets": 6}
_behave_dir = Path(__file__).parent.parent.parent
_headers = {}


def headers(user: str) -> dict:
    """ login once per user per run; JSON:API content type """
    if user not in _headers:
        _headers[user] = {**test_utils.login(user), **JSON}
    return _headers[user]


def get_truncated_scenario_name(scenario_name: str) -> str:
    """Return a filesystem-safe name <= 25 chars for use as the logic log filename."""
    return re.sub(r'[\s()/\\,]', '_', scenario_name)[:25]


def logic_log_file(scenario_name: str) -> str:
    return str(_behave_dir / "logs" / "scenario_logic_logs" / f"{scenario_name}.log")


def open_logic_log(context):
    """ prt once per scenario, before its first API call """
    if getattr(context, "log_opened_for", None) != context.scenario.name:
        context.scenario_name = get_truncated_scenario_name(context.scenario.name)
        test_utils.prt(f'\n\n\n{context.scenario_name} - starting test\n\n', context.scenario_name)
        context.log_opened_for = context.scenario.name


def read(typ: str, key) -> dict:
    r = requests.get(f"{API}/{typ}/{key}", headers=headers("sam"))
    assert r.status_code == 200, f"GET {typ} {key}: {r.status_code} {r.text}"
    return r.json()["data"]["attributes"]


def children(order_id, collection: str) -> list:
    r = requests.get(f"{API}/Order/{order_id}/{collection}", headers=headers("sam"))
    assert r.status_code == 200, r.text
    return r.json()["data"]


def post(user: str, typ: str, attributes: dict):
    return requests.post(f"{API}/{typ}/", headers=headers(user), json={"data": {"type": typ, "attributes": attributes}})


def patch(user: str, typ: str, key, attributes: dict):
    return requests.patch(f"{API}/{typ}/{key}/", headers=headers(user),
                          json={"data": {"type": typ, "id": str(key), "attributes": attributes}})


def press(user: str, typ: str, key, action: str):
    return requests.post(f"{API}/{typ}/{key}/{action}", headers=headers(user), json={})


def new_customer(context, credit_limit: int) -> int:
    open_logic_log(context)
    r = post("sam", "Customer", {"name": f"Test {time.time_ns()}", "credit_limit": credit_limit})
    assert r.status_code == 201, r.text
    return int(r.json()["data"]["id"])


def new_order(context, customer_id: int, quantity: int = 0, product: str = None):
    """ an Order for the Customer, with one Item unless quantity is 0; keeps the last response """
    r = post("sam", "Order", {"customer_id": customer_id, "notes": "behave test"})
    assert r.status_code == 201, r.text
    order_id = int(r.json()["data"]["id"])
    context.response = r
    if quantity:
        r = post("sam", "Item", {"order_id": order_id, "product_id": PRODUCTS[product], "quantity": quantity})
        context.response = r
        if r.status_code == 201:
            context.item_ids.append(int(r.json()["data"]["id"]))
    return order_id


def approval_task(context) -> dict:
    tasks = children(context.order_id, "SysTaskOrderApprovalList")
    assert tasks, f"Order {context.order_id} has no approval task"
    return tasks[-1]


def fulfillment_task(context) -> dict:
    tasks = children(context.order_id, "SysTaskOrderFulfillmentList")
    assert tasks, f"Order {context.order_id} has no fulfillment task"
    return tasks[-1]


def task_of(context, kind: str) -> dict:
    return approval_task(context) if kind == "approval" else fulfillment_task(context)


TASK_TYPE = {"approval": "SysTaskOrderApproval", "fulfillment": "SysTaskOrderFulfillment"}


def _init(context):
    context.item_ids = []
    context.response = None
    context.timer_response = None


# ---------------------------------------------------------------- Given

@given('a new Customer with credit limit {limit:d}')
def step_new_customer(context, limit):
    _init(context)
    context.customer_id = new_customer(context, limit)


@given('a second new Customer with credit limit {limit:d}')
def step_second_customer(context, limit):
    context.customer2_id = new_customer(context, limit)


@given('an Order of {quantity:d} {product} awaiting approval')
def step_order_awaiting_approval(context, quantity, product):
    _init(context)
    context.customer_id = new_customer(context, 5000)
    context.order_id = new_order(context, context.customer_id, quantity, product)
    r = press("sam", "Order", context.order_id, "submit")
    assert r.status_code == 200, r.text
    assert read("Order", context.order_id)["order_status"] == "Awaiting Approval"


@given('an Order of {quantity:d} {product} ready to ship')
def step_order_ready_to_ship(context, quantity, product):
    _init(context)
    context.customer_id = new_customer(context, 2000)
    context.order_id = new_order(context, context.customer_id, quantity, product)
    r = press("sam", "Order", context.order_id, "submit")
    assert r.status_code == 200, r.text
    assert read("Order", context.order_id)["order_status"] == "Ready to Ship"


# ---------------------------------------------------------------- When (also used as And in Given)

@given('sam creates an empty Order')
def step_empty_order(context):
    context.order_id = new_order(context, context.customer_id)


@given('sam creates a second Order with {quantity:d} {product}')
def step_second_order(context, quantity, product):
    context.order2_id = new_order(context, context.customer_id, quantity, product)


@when('sam creates an Order with {quantity:d} {product}')
def step_create_order(context, quantity, product):
    context.order_id = new_order(context, context.customer_id, quantity, product)


@given('sam creates an Order with {quantity:d} {product}')
def step_given_create_order(context, quantity, product):
    step_create_order(context, quantity, product)
    assert context.response.status_code == 201, context.response.text


@given('sam adds {quantity:d} {product} to the Order')
def step_add_item(context, quantity, product):
    r = post("sam", "Item", {"order_id": context.order_id, "product_id": PRODUCTS[product], "quantity": quantity})
    assert r.status_code == 201, r.text
    context.item_ids.append(int(r.json()["data"]["id"]))


@when('sam changes the Item quantity to {quantity:d}')
def step_change_quantity(context, quantity):
    context.response = patch("sam", "Item", context.item_ids[0], {"quantity": quantity})


@when('sam changes the Item product to {product}')
def step_change_product(context, product):
    context.response = patch("sam", "Item", context.item_ids[0], {"product_id": PRODUCTS[product]})


@when('sam deletes the first Item')
def step_delete_item(context):
    context.response = requests.delete(f"{API}/Item/{context.item_ids[0]}/", headers=headers("sam"))


@when('sam moves the Order to the second Customer')
def step_move_order(context):
    context.response = patch("sam", "Order", context.order_id, {"customer_id": context.customer2_id})


@when('sam moves the first Item to the second Order')
def step_move_item(context):
    context.response = patch("sam", "Item", context.item_ids[0], {"order_id": context.order2_id})


@when('{user} presses {action} on the Order')
def step_press_order(context, user, action):
    context.response = press(user, "Order", context.order_id, action)


@given('{user} presses {action} on the Order')
def step_given_press_order(context, user, action):
    step_press_order(context, user, action)
    assert context.response.status_code == 200, context.response.text


@when('{user} presses {action} on the {kind} task')
def step_press_task(context, user, action, kind):
    task = task_of(context, kind)
    context.response = press(user, TASK_TYPE[kind], task["id"], action)


@given('{user} presses {action} on the {kind} task')
def step_given_press_task(context, user, action, kind):
    step_press_task(context, user, action, kind)
    assert context.response.status_code == 200, context.response.text


@given('{user} sets the approval task decision comment to "{text}"')
def step_set_comment(context, user, text):
    r = patch(user, "SysTaskOrderApproval", approval_task(context)["id"], {"decision_comment": text})
    assert r.status_code == 200, r.text


@when('{user} sets the approval task action to "{action}"')
def step_set_task_action(context, user, action):
    context.response = patch(user, "SysTaskOrderApproval", approval_task(context)["id"], {"task_action": action})


@when('{user} sets the approval task claimed_by to "{value}"')
def step_set_claimed_by(context, user, value):
    context.response = patch(user, "SysTaskOrderApproval", approval_task(context)["id"], {"claimed_by": value})


@when('{user} creates an approval task for the Order')
def step_post_task(context, user):
    context.response = post(user, "SysTaskOrderApproval", {"order_id": context.order_id})


@when('{user} sets the Order action to "{action}"')
def step_set_order_action(context, user, action):
    context.response = patch(user, "Order", context.order_id, {"order_action": action})


@when('{user} sets the Order status to "{status}"')
def step_set_order_status(context, user, status):
    context.response = patch(user, "Order", context.order_id, {"order_status": status})


@when('{user} sets the Order date_shipped to "{value}"')
def step_set_date_shipped(context, user, value):
    context.response = patch(user, "Order", context.order_id, {"date_shipped": value})


@when('{user} changes the Order notes')
def step_change_notes(context, user):
    context.response = patch(user, "Order", context.order_id, {"notes": "behave test: notes changed"})


@when("the approval's Respond By passes and the escalation timer runs")
def step_timer(context):
    context.timer_response = requests.post(f"{HOST}/timers/debug/approval_escalation?key={approval_task(context)['id']}",
                                           headers=headers("joe"))


@when('the escalation timer runs again on the approval task')
def step_timer_again(context):
    step_timer(context)


# ---------------------------------------------------------------- Then

@then('the request succeeds')
def step_succeeds(context):
    r = context.response
    assert r.status_code in (200, 201, 204), f"expected success, got {r.status_code}: {r.text}"


@then('the request is rejected with "{text}"')
def step_rejected(context, text):
    r = context.response
    assert r.status_code >= 400, f"expected a rejection, got {r.status_code}: {r.text}"
    assert text in r.text, f"expected '{text}' in: {r.text}"


@then('the timer call succeeds')
def step_timer_succeeds(context):
    r = context.timer_response
    assert r.status_code == 200, r.text
    assert "1 done" in r.json()["outcome"], r.text


@then('the timer call is refused')
def step_timer_refused(context):
    assert context.timer_response.status_code == 409, context.timer_response.text


def _equals(actual, expected):
    return abs(float(actual or 0) - float(expected)) < 0.005


@then('the Customer balance is {amount:d}')
def step_balance(context, amount):
    actual = read("Customer", context.customer_id)["balance"]
    assert _equals(actual, amount), f"balance {actual}, expected {amount}"


@then('the second Customer balance is {amount:d}')
def step_balance2(context, amount):
    actual = read("Customer", context.customer2_id)["balance"]
    assert _equals(actual, amount), f"balance {actual}, expected {amount}"


@then('the Order amount_total is {amount:d}')
def step_amount_total(context, amount):
    actual = read("Order", context.order_id)["amount_total"]
    assert _equals(actual, amount), f"amount_total {actual}, expected {amount}"


@then('the second Order amount_total is {amount:d}')
def step_amount_total2(context, amount):
    actual = read("Order", context.order2_id)["amount_total"]
    assert _equals(actual, amount), f"amount_total {actual}, expected {amount}"


@then('the Order item_count is {count:d}')
def step_item_count(context, count):
    actual = read("Order", context.order_id)["item_count"]
    assert actual == count, f"item_count {actual}, expected {count}"


@then('the second Order item_count is {count:d}')
def step_item_count2(context, count):
    actual = read("Order", context.order2_id)["item_count"]
    assert actual == count, f"item_count {actual}, expected {count}"


@then('the Item unit_price is {price:d}')
def step_unit_price(context, price):
    actual = read("Item", context.item_ids[0])["unit_price"]
    assert _equals(actual, price), f"unit_price {actual}, expected {price}"


@then('the Item amount is {amount:d}')
def step_item_amount(context, amount):
    actual = read("Item", context.item_ids[0])["amount"]
    assert _equals(actual, amount), f"amount {actual}, expected {amount}"


@then('the Order status is "{status}"')
def step_order_status(context, status):
    actual = read("Order", context.order_id)["order_status"]
    assert actual == status, f"order_status {actual}, expected {status}"


@then('the Order date_shipped is today')
def step_date_shipped(context):
    actual = read("Order", context.order_id)["date_shipped"]
    assert actual == str(datetime.date.today()), f"date_shipped {actual}, expected today"


@then('the Order has no {kind} task')
def step_no_task(context, kind):
    collection = "SysTaskOrderApprovalList" if kind == "approval" else "SysTaskOrderFulfillmentList"
    tasks = children(context.order_id, collection)
    assert not tasks, f"expected no {kind} task, found {tasks}"


@then('the {kind} task is "{status}" for "{role}"')
def step_task_status(context, kind, status, role):
    task = task_of(context, kind)["attributes"]
    assert task["task_status"] == status, f"task_status {task['task_status']}, expected {status}"
    assert task["assigned_role"] == role, f"assigned_role {task['assigned_role']}, expected {role}"


@then('the {kind} task is claimed by "{user}"')
@given('the {kind} task is claimed by "{user}"')
def step_task_claimed_by(context, kind, user):
    task = task_of(context, kind)["attributes"]
    assert task["claimed_by"] == user and task["claimed_on"], f"claimed_by {task['claimed_by']}, expected {user}"


@then('the {kind} task is claimed by nobody')
def step_task_claimed_by_nobody(context, kind):
    task = task_of(context, kind)["attributes"]
    assert task["claimed_by"] is None and task["claimed_on"] is None, f"claimed_by {task['claimed_by']}, expected none"


@then('the approval task was created by "{user}" for amount {amount:d}')
def step_task_created(context, user, amount):
    task = approval_task(context)["attributes"]
    assert task["created_by"] == user and task["created_on"], f"created_by {task['created_by']}, expected {user}"
    assert _equals(task["created_amount_total"], amount), f"created_amount_total {task['created_amount_total']}"


@then('the fulfillment task was created by "{user}"')
def step_ftask_created(context, user):
    task = fulfillment_task(context)["attributes"]
    assert task["created_by"] == user and task["created_on"], f"created_by {task['created_by']}, expected {user}"


@then('the approval task was decided by "{user}" for amount {amount:d}')
def step_task_decided(context, user, amount):
    task = approval_task(context)["attributes"]
    assert task["decided_by"] == user and task["decided_on"], f"decided_by {task['decided_by']}, expected {user}"
    assert _equals(task["decided_amount_total"], amount), f"decided_amount_total {task['decided_amount_total']}"


@then('the fulfillment task was decided by "{user}"')
def step_ftask_decided(context, user):
    task = fulfillment_task(context)["attributes"]
    assert task["decided_by"] == user and task["decided_on"], f"decided_by {task['decided_by']}, expected {user}"


@then('the approval task was escalated')
def step_task_escalated(context):
    task = approval_task(context)["attributes"]
    assert task["escalated_on"], "escalated_on is not set"


@then('the approval task Respond By is {days:d} days from now')
def step_respond_by(context, days):
    task = approval_task(context)["attributes"]
    respond_by = datetime.datetime.fromisoformat(task["respond_by"])
    expected = datetime.datetime.now() + datetime.timedelta(days=days)
    assert abs((respond_by - expected).total_seconds()) < 120, f"respond_by {respond_by}, expected about {expected}"


@then('the logic log shows "{text}"')
def step_logic_log(context, text):
    log_file = logic_log_file(context.scenario_name)
    assert test_utils.does_file_contain(text, log_file), f"Logic Log missing '{text}' in {log_file}"


def messages_sent(context) -> int:
    """ order_shipped messages for this Order in the scenario's logic log. The rule logs each one whether or not a Kafka
    broker answers, so this checks what is sent, and how often; not that a broker delivered it """
    time.sleep(0.5)
    log_file = Path(logic_log_file(context.scenario_name))
    text = log_file.read_text(encoding="utf-8") if log_file.is_file() else ""
    assert text, f"no logic log: {log_file}"
    return len(re.findall(rf"publish_kafka_message: topic='order_shipped', key=\{{'id': {context.order_id}\}}", text))


@then('the Order id is sent to order_shipped once')
def step_sent_once(context):
    count = messages_sent(context)
    assert count == 1, f"order_shipped sent {count} times, expected once"


@then('nothing is sent to order_shipped')
def step_not_sent(context):
    count = messages_sent(context)
    assert count == 0, f"order_shipped sent {count} times, expected none"


@when('{user} logs in with password p')
def step_login(context, user):
    """ Users: a person in the process logs in (roles are covered by the scenarios that depend on them) """
    context.login = requests.post(f"{API}/auth/login", json={"username": user, "password": "p"})
    context.login_user = user


@then('the login succeeds')
def step_login_succeeds(context):
    r = context.login
    assert r.status_code == 200 and r.json().get("access_token"), f"{context.login_user} login: {r.status_code} {r.text}"
