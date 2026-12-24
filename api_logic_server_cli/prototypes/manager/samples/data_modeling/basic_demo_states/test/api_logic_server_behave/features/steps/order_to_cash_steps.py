"""
Steps for the Order to Cash features: Check Credit, Order Fulfillment, Order Payment, Notify Shipping.

Each scenario makes its own Customers (named with a timestamp) and uses three Products made once per run:
    Part (100.00), Other Part (50.00), Green Part (10.00, green)
so the tests repeat on the same database.

Labels: Customers and Orders are named in the scenario ("C1", "O1"); Items are "<order>-<n>", in the order added.
Users: admin (role sa, not a manager) does the work; u2 is the manager.
"""
import re
import time
from decimal import Decimal
from pathlib import Path

import requests
from behave import given, when, then

import test_utils

API = 'http://localhost:5656/api'
LOGS = Path(__file__).resolve().parent.parent.parent / 'logs' / 'scenario_logic_logs'
RUN = time.strftime('%H%M%S')

_headers = {}
_products = {}


# ---------------------------------------------------------------------------------------------------------------------
# API helpers
# ---------------------------------------------------------------------------------------------------------------------

def headers(user: str = 'admin') -> dict:
    """Bearer token for user (logged in once per run)."""
    if user not in _headers:
        _headers[user] = test_utils.login(user)
    return _headers[user]


def post(resource: str, attributes: dict, user: str = 'admin') -> requests.Response:
    body = {"data": {"type": resource, "attributes": attributes}}
    return requests.post(f'{API}/{resource}/', json=body, headers=headers(user))


def patch(resource: str, id: int, attributes: dict, user: str = 'admin') -> requests.Response:
    body = {"data": {"type": resource, "id": str(id), "attributes": attributes}}
    return requests.patch(f'{API}/{resource}/{id}/', json=body, headers=headers(user))


def get(resource: str, id: int) -> dict:
    r = requests.get(f'{API}/{resource}/{id}/', headers=headers())
    assert r.status_code == 200, f'GET {resource}/{id}: {r.status_code} {r.text}'
    return r.json()['data']['attributes']


def action(order_id: int, name: str, user: str = 'admin') -> requests.Response:
    """The button: POST /api/Order/<id>/<action>."""
    return requests.post(f'{API}/Order/{order_id}/{name}', json={"meta": {"args": {}}}, headers=headers(user))


def created_id(r: requests.Response, what: str) -> int:
    assert r.status_code in (200, 201), f'{what}: {r.status_code} {r.text}'
    return int(r.json()['data']['id'])


def product_id(name: str) -> int:
    if not _products:
        for each_name, price, green in (('Part', 100, False), ('Other Part', 50, False), ('Green Part', 10, True)):
            r = post('Product', {"name": f'{each_name} {RUN}', "unit_price": price, "green": green})
            _products[each_name] = created_id(r, f'Product {each_name}')
    return _products[name]


def log_scenario(context):
    """Logic log for this scenario: once, before its first API call."""
    if not getattr(context, 'logged', False):
        context.logged = True
        context.customers, context.orders, context.items = {}, {}, {}
        test_utils.prt(f'\n{context.scenario.name}\n', context.scenario.name)


def add_item(context, order: str, quantity: int, product: str) -> requests.Response:
    r = post('Item', {"order_id": context.orders[order], "product_id": product_id(product), "quantity": quantity})
    if r.status_code in (200, 201):
        label = f'{order}-{1 + sum(1 for each in context.items if each.startswith(f"{order}-"))}'
        context.items[label] = int(r.json()['data']['id'])
    return r


def add_order(context, order: str, customer: str):
    r = post('Order', {"customer_id": context.customers[customer], "notes": f'{context.scenario.name}'})
    context.orders[order] = created_id(r, f'Order {order}')


def expected(value: str):
    """A Then value: "text", set, not set, True, False, or a number."""
    value = value.strip()
    if value.startswith('"'):
        return value.strip('"')
    if value in ('True', 'False'):
        return value == 'True'
    return Decimal(value)


def check(actual, value: str, what: str):
    if value == 'set':
        assert actual is not None, f'{what} is not set'
    elif value == 'not set':
        assert actual is None, f'{what} is set: {actual}'
    else:
        want = expected(value)
        if isinstance(want, Decimal):
            assert Decimal(str(actual or 0)) == want, f'{what} is {actual}, expected {want}'
        elif isinstance(want, bool):
            assert bool(actual) == want, f'{what} is {actual}, expected {want}'
        else:
            assert actual == want, f'{what} is {actual!r}, expected {want!r}'


def literal(value: str):
    value = value.strip()
    return value.strip('"') if value.startswith('"') else Decimal(value)


def log_text(context) -> str:
    name = re.sub(r'[^\w.-]', '_', context.scenario.name[:25]).lstrip('.')
    path = LOGS / f'{name}.log'
    return path.read_text(encoding='utf-8') if path.is_file() else ''


# ---------------------------------------------------------------------------------------------------------------------
# Given
# ---------------------------------------------------------------------------------------------------------------------

@given('a Customer "{customer}" with credit limit {limit:d}')
def step_customer(context, customer, limit):
    log_scenario(context)
    r = post('Customer', {"name": f'{customer} {context.scenario.name[:30]} {time.time_ns()}', "credit_limit": limit, "balance": 0})
    context.customers[customer] = created_id(r, f'Customer {customer}')


@given('an Order "{order}" for "{customer}" with {quantity:d} "{product}"')
def step_order_with(context, order, customer, quantity, product):
    add_order(context, order, customer)
    r = add_item(context, order, quantity, product)
    assert r.status_code in (200, 201), f'Item for {order}: {r.status_code} {r.text}'


@given('an Order "{order}" for "{customer}"')
def step_order(context, order, customer):
    add_order(context, order, customer)


@given('Order "{order}" gets {quantity:d} "{product}"')
def step_given_add_item(context, order, quantity, product):
    r = add_item(context, order, quantity, product)
    assert r.status_code in (200, 201), f'Item for {order}: {r.status_code} {r.text}'


@given('Order "{order}" went through "{actions}"')
def step_went_through(context, order, actions):
    for each in [a.strip() for a in actions.split(',')]:
        r = action(context.orders[order], each)
        assert r.status_code == 200, f'{each} on {order}: {r.status_code} {r.text}'


# ---------------------------------------------------------------------------------------------------------------------
# When
# ---------------------------------------------------------------------------------------------------------------------

@when('an Order "{order}" for "{customer}" gets {quantity:d} "{product}"')
def step_when_order_with(context, order, customer, quantity, product):
    add_order(context, order, customer)
    context.response = add_item(context, order, quantity, product)


@when('Order "{order}" gets {quantity:d} "{product}"')
def step_when_add_item(context, order, quantity, product):
    context.response = add_item(context, order, quantity, product)


@when('"{name}" is done on Order "{order}"')
def step_action(context, name, order):
    context.response = action(context.orders[order], name)


@when('user "{user}" does "{name}" on Order "{order}"')
def step_user_action(context, user, name, order):
    context.response = action(context.orders[order], name, user)


@when('the quantity of Item "{item}" is changed to {quantity:d}')
def step_quantity(context, item, quantity):
    context.response = patch('Item', context.items[item], {"quantity": quantity})


@when('the Product of Item "{item}" is changed to "{product}"')
def step_product(context, item, product):
    context.response = patch('Item', context.items[item], {"product_id": product_id(product)})


@when('Item "{item}" is deleted')
def step_delete_item(context, item):
    context.response = requests.delete(f'{API}/Item/{context.items[item]}/', headers=headers())


@when('Order "{order}" is deleted')
def step_delete_order(context, order):
    context.response = requests.delete(f'{API}/Order/{context.orders[order]}/', headers=headers())


@then('Order "{order}" no longer exists')
def step_order_gone(context, order):
    r = requests.get(f'{API}/Order/{context.orders[order]}/', headers=headers())
    assert r.status_code == 404, f'expected 404, got {r.status_code} {r.text}'


@when('Item "{item}" is moved to Order "{order}"')
def step_move_item(context, item, order):
    context.response = patch('Item', context.items[item], {"order_id": context.orders[order]})


@when('Order "{order}" is moved to Customer "{customer}"')
def step_move_order(context, order, customer):
    context.response = patch('Order', context.orders[order], {"customer_id": context.customers[customer]})


@when('Order "{order}" {attribute} is set directly to {value}')
def step_set_order(context, order, attribute, value):
    context.response = patch('Order', context.orders[order], {attribute: str(literal(value)) if attribute != 'discount_percent' else float(literal(value))})


@when('Item "{item}" {attribute} is set directly to {value}')
def step_set_item(context, item, attribute, value):
    context.response = patch('Item', context.items[item], {attribute: float(literal(value))})


# ---------------------------------------------------------------------------------------------------------------------
# Then
# ---------------------------------------------------------------------------------------------------------------------

@then('the change is accepted')
def step_accepted(context):
    r = context.response
    assert r.status_code in (200, 201, 204), f'expected accepted, got {r.status_code} {r.text}'


@then('the change is rejected')
def step_rejected(context):
    r = context.response
    assert r.status_code >= 400, f'expected rejected, got {r.status_code} {r.text}'


@then('the change is rejected with "{message}"')
def step_rejected_with(context, message):
    r = context.response
    assert r.status_code >= 400, f'expected rejected, got {r.status_code} {r.text}'
    assert message in r.text, f'expected "{message}" in {r.text}'


@then('Customer "{customer}" {attribute} is {value}')
def step_customer_is(context, customer, attribute, value):
    check(get('Customer', context.customers[customer]).get(attribute), value, f'Customer {customer} {attribute}')


@then('Order "{order}" {attribute} is {value}')
def step_order_is(context, order, attribute, value):
    check(get('Order', context.orders[order]).get(attribute), value, f'Order {order} {attribute}')


@then('Item "{item}" {attribute} is {value}')
def step_item_is(context, item, attribute, value):
    check(get('Item', context.items[item]).get(attribute), value, f'Item {item} {attribute}')


@then('the logic log shows "{text}" once')
def step_log_once(context, text):
    count = log_text(context).count(text)
    assert count == 1, f'"{text}" appears {count} times in the logic log'


@then('the logic log does not show "{text}"')
def step_log_not(context, text):
    assert text not in log_text(context), f'"{text}" is in the logic log'
