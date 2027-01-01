"""
Steps for the demo_eai features: Check Credit, B2B Order Integration, Kafka Subscribe Order Integration,
Kafka Publish Shipping Notification, Row-Level Security, Order Flow Dashboard.

Every scenario creates its own timestamped customer (repeatable runs). Changes go through the API, so the rules run
as they do for any client. Step patterns are ordered most specific first (testing.md, Rule #0.5).
"""
import datetime, json, re, time
from decimal import Decimal
from pathlib import Path

import requests
import test_utils
from behave import *

BASE = 'http://localhost:5656'
API = f'{BASE}/api'
JSONAPI = {'Content-Type': 'application/vnd.api+json'}
PROJECT_DIR = Path(__file__).parent.parent.parent.parent.parent
BEHAVE_DIR = Path(__file__).parent.parent.parent
MODE_FILE = BEHAVE_DIR / 'logs' / 'delivery_modes.json'
MESSAGE_DIR = BEHAVE_DIR / 'logs' / 'messages'

_headers = {}


def H(user: str = 'admin') -> dict:
    """Auth header for user (cached per user)."""
    if user not in _headers:
        _headers[user] = test_utils.login(user)
    return _headers[user]


def unique(label: str) -> str:
    return f'{label} {int(time.time() * 1000)}'


def scenario_log(context) -> Path:
    return BEHAVE_DIR / 'logs' / 'scenario_logic_logs' / f'{context.scenario_name}.log'


def begin(context):
    """Open this scenario's logic log, once, before its first API call (testing.md, Logic Log Integration)."""
    if getattr(context, 'scenario_name', None) == re.sub(r'[\s()/\\]', '_', context.scenario.name)[:25]:
        return
    context.scenario_name = re.sub(r'[\s()/\\]', '_', context.scenario.name)[:25]
    test_utils.prt(f'\n\n{context.scenario.name} - starting\n', context.scenario_name)


def get_row(resource: str, row_id, user='admin'):
    r = requests.get(f'{API}/{resource}/{row_id}', headers=H(user))
    if r.status_code == 404:
        return None
    assert r.status_code == 200, f'GET {resource}/{row_id}: {r.status_code} {r.text}'
    return r.json()['data']['attributes']


def post(resource: str, attributes: dict):
    r = requests.post(f'{API}/{resource}/', json={'data': {'type': resource, 'attributes': attributes}},
                      headers={**H(), **JSONAPI})
    return r


def patch(resource: str, row_id, attributes: dict):
    return requests.patch(f'{API}/{resource}/{row_id}',
                          json={'data': {'type': resource, 'id': str(row_id), 'attributes': attributes}},
                          headers={**H(), **JSONAPI})


def delete(resource: str, row_id):
    return requests.delete(f'{API}/{resource}/{row_id}', headers=H())


_product_ids = {}


def product_id(name: str) -> int:
    if not _product_ids:
        r = requests.get(f'{API}/Product/', params={'page[limit]': 100}, headers=H())
        for each in r.json()['data']:
            _product_ids[each['attributes']['name']] = int(each['id'])
    return _product_ids[name]


def num(value) -> Decimal:
    return Decimal(str(value or 0))


def create_customer(context, credit_limit: int, which: str = 'customer'):
    begin(context)
    name = unique('Test Customer')
    r = post('Customer', {'name': name, 'credit_limit': credit_limit})
    assert r.status_code in (200, 201), f'create customer: {r.text}'
    setattr(context, f'{which}_id', int(r.json()['data']['id']))
    setattr(context, f'{which}_name', name)


def create_order(context, items: list, which: str = 'order'):
    """Create an Order, then its Items; context.<which>_id, context.item_ids. Sets context.order_rejected_text."""
    begin(context)
    r = post('Order', {'customer_id': context.customer_id, 'notes': unique('test order')})
    assert r.status_code in (200, 201), f'create order: {r.text}'
    order_id = int(r.json()['data']['id'])
    setattr(context, f'{which}_id', order_id)
    context.rejected_text = None
    ids = []
    for qty, product in items:
        r = post('Item', {'order_id': order_id, 'product_id': product_id(product), 'quantity': qty})
        if r.status_code not in (200, 201):
            context.rejected_text = r.text
            break
        ids.append(int(r.json()['data']['id']))
    if which == 'order':
        context.item_ids = ids


def items_of(text: str) -> list:
    """'2 Widget and 1 Gadget' -> [(2, 'Widget'), (1, 'Gadget')]"""
    result = []
    for part in text.split(' and '):
        qty, product = part.strip().split(' ', 1)
        result.append((int(qty), product.strip()))
    return result


# ---------- Given: customers and orders (specific before general) ----------

@given('a second new customer with credit limit {limit:d}')
def step_impl(context, limit):
    create_customer(context, limit, which='second_customer')


@given('a new customer with credit limit {limit:d}')
def step_impl(context, limit):
    create_customer(context, limit)


@given('a second unshipped order with {items}')
def step_impl(context, items):
    create_order(context, items_of(items), which='second_order')
    assert context.rejected_text is None, context.rejected_text


@given('an unshipped order with {items}')
def step_impl(context, items):
    create_order(context, items_of(items))
    assert context.rejected_text is None, context.rejected_text


@given('the order is shipped')
@when('the order is shipped')
def step_impl(context):
    r = patch('Order', context.order_id, {'date_shipped': datetime.date.today().isoformat()})
    assert r.status_code == 200, r.text


# ---------- When: Check Credit ----------

@when('an order is created with {items}')
def step_impl(context, items):
    create_order(context, items_of(items))


@when('the item quantity is changed to {qty:d}')
def step_impl(context, qty):
    r = patch('Item', context.item_ids[0], {'quantity': qty})
    context.change_status, context.change_text = r.status_code, r.text


@when('the item unit price is set to {price:d}')
def step_impl(context, price):
    r = patch('Item', context.item_ids[0], {'unit_price': price})
    context.change_status, context.change_text = r.status_code, r.text


@when("the item's product is changed to {product}")
def step_impl(context, product):
    r = patch('Item', context.item_ids[0], {'product_id': product_id(product)})
    assert r.status_code == 200, r.text


@when('an item with {qty:d} {product} is added')
def step_impl(context, qty, product):
    r = post('Item', {'order_id': context.order_id, 'product_id': product_id(product), 'quantity': qty})
    assert r.status_code in (200, 201), r.text


@when('the first item is moved to the second order')
def step_impl(context):
    r = patch('Item', context.item_ids[0], {'order_id': context.second_order_id})
    assert r.status_code == 200, r.text


@when('the first item is deleted')
def step_impl(context):
    r = delete('Item', context.item_ids[0])
    assert r.status_code in (200, 204), r.text
    context.item_ids = context.item_ids[1:]


@when('the order is deleted')
def step_impl(context):
    for item_id in context.item_ids:
        r = delete('Item', item_id)
        assert r.status_code in (200, 204), r.text
    r = delete('Order', context.order_id)
    assert r.status_code in (200, 204), r.text


@when('the order is moved to the second customer')
def step_impl(context):
    r = patch('Order', context.order_id, {'customer_id': context.second_customer_id})
    assert r.status_code == 200, r.text


@when('the order is unshipped')
def step_impl(context):
    r = patch('Order', context.order_id, {'date_shipped': None})
    assert r.status_code == 200, r.text


@when('the order is moved to day {day}')
def step_impl(context, day):
    r = patch('Order', context.order_id, {'CreatedOnDay': day})
    assert r.status_code == 200, r.text


@given('the order notes are changed')
@when('the order notes are changed')
def step_impl(context):
    r = patch('Order', context.order_id, {'notes': unique('changed notes')})
    assert r.status_code == 200, r.text


# ---------- Then: Check Credit ----------

@then('the item unit prices are copied from the products')
def step_impl(context):
    for item_id in context.item_ids:
        item = get_row('Item', item_id)
        product = get_row('Product', item['product_id'])
        assert num(item['unit_price']) == num(product['unit_price']), f'item {item_id}: {item} vs {product}'


@then('the order is accepted')
def step_impl(context):
    assert context.rejected_text is None, context.rejected_text


@then('the order is rejected with "{text}"')
def step_impl(context, text):
    assert context.rejected_text is not None, 'the order was accepted'
    assert text in context.rejected_text, context.rejected_text


@then('the change is rejected with "{text}"')
def step_impl(context, text):
    assert context.change_status == 400, f'{context.change_status}: {context.change_text}'
    assert text in context.change_text, context.change_text


@then('the item unit price is {expected:d}')
def step_impl(context, expected):
    assert num(get_row('Item', context.item_ids[0])['unit_price']) == expected


@then('the item amount is {expected:d}')
def step_impl(context, expected):
    assert num(get_row('Item', context.item_ids[0])['amount']) == expected


@then('the second order total is {expected:d}')
def step_impl(context, expected):
    assert num(get_row('Order', context.second_order_id)['amount_total']) == expected


@then('the order total is {expected:d}')
def step_impl(context, expected):
    actual = num(get_row('Order', context.order_id)['amount_total'])
    assert actual == expected, f'order total {actual}, expected {expected}'


@then('the second customer balance is {expected:d}')
def step_impl(context, expected):
    assert num(get_row('Customer', context.second_customer_id)['balance']) == expected


@then('the customer balance is {expected:d}')
def step_impl(context, expected):
    actual = num(get_row('Customer', context.customer_id)['balance'])
    assert actual == expected, f'balance {actual}, expected {expected}'


# ---------- B2B Order Integration ----------

@given('a partner posts an order with {items}')
@when('a partner posts an order with {items}')
def step_impl(context, items):
    begin(context)
    data = {'Account': context.customer_name, 'Notes': unique('partner order'),
            'Items': [{'Name': p, 'QuantityOrdered': q} for q, p in items_of(items)]}
    r = requests.post(f'{API}/OrderB2B/OrderB2B', json={'meta': {'method': 'OrderB2B', 'args': {'data': data}}},
                      headers=H())
    context.b2b_status, context.b2b_text = r.status_code, r.text
    context.request_id = None
    found = requests.get(f'{API}/OrderB2bRequest/', params={'sort': '-id', 'page[limit]': 10}, headers=H())
    for each in found.json()['data']:
        if data['Notes'] in (each['attributes'].get('payload') or ''):
            context.request_id = int(each['id'])
            break


@when('the partner request is set back to not processed')
def step_impl(context):
    r = patch('OrderB2bRequest', context.request_id, {'is_processed': False})
    assert r.status_code == 200, r.text


@then('the partner order is accepted')
def step_impl(context):
    assert context.b2b_status == 200, context.b2b_text


@then('the partner order is rejected with "{text}"')
def step_impl(context, text):
    assert context.b2b_status == 400, f'{context.b2b_status}: {context.b2b_text}'
    assert text in context.b2b_text, context.b2b_text


@then('the partner request is recorded as processed')
def step_impl(context):
    request = get_row('OrderB2bRequest', context.request_id)
    assert request['is_processed'] and not request['error_text'], request


@then('the partner request is recorded with its error')
def step_impl(context):
    request = get_row('OrderB2bRequest', context.request_id)
    assert not request['is_processed'] and 'exceeds credit' in (request['error_text'] or ''), request


# ---------- Kafka Subscribe (mode-aware: testing.md, Step 1d) ----------

def record_mode(context, mode, broker=None):
    """Remember how this scenario's message was delivered, for the traceability report."""
    modes = json.loads(MODE_FILE.read_text()) if MODE_FILE.is_file() else {}
    modes[f'{context.feature.name} / {context.scenario.name}'] = {'mode': mode, **({'broker': broker} if broker else {})}
    MODE_FILE.parent.mkdir(parents=True, exist_ok=True)
    MODE_FILE.write_text(json.dumps(modes, indent=2))


def wait_for_blob(marker: str, timeout=30):
    """Live Kafka is asynchronous: poll until the blob carrying marker is processed or has error_text."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        r = requests.get(f'{API}/OrderB2bMessage/', params={'sort': '-id', 'page[limit]': 30}, headers=H())
        for each in r.json()['data']:
            a = each['attributes']
            if marker in (a.get('payload') or '') and (a.get('is_processed') or a.get('error_text')):
                return int(each['id']), a
        time.sleep(0.5)
    return None, None


def deliver_message(context, account: str, items: list, mode: str = 'auto'):
    """Deliver an order_b2b message through the debug endpoint; normalize the outcome for both modes."""
    begin(context)
    marker = unique('message')
    MESSAGE_DIR.mkdir(parents=True, exist_ok=True)
    path = MESSAGE_DIR / f'{marker.replace(" ", "_")}.json'
    path.write_text(json.dumps({'Account': account, 'Notes': marker,
                                'Items': [{'Name': p, 'QuantityOrdered': q} for q, p in items]}))
    r = requests.get(f'{BASE}/consume_debug/order_b2b',
                     params={'file': str(path.relative_to(PROJECT_DIR)), 'mode': mode}, headers=H())
    body = r.json()
    context.consumed, context.blob_id, context.error_text = False, None, None
    if r.status_code == 409:
        context.scenario.skip(body.get('error', 'live Kafka is not available'))
        return
    record_mode(context, body['mode'], body.get('broker'))
    if body['mode'] == 'simulated':
        context.consumed, context.blob_id, context.error_text = bool(body.get('success')), body.get('blob_id'), body.get('error')
        return
    assert body.get('published'), f'live publish failed: {r.text}'
    context.blob_id, a = wait_for_blob(marker)
    assert context.blob_id, f'no processed blob for {marker} within 30 s'
    context.error_text = a.get('error_text')
    context.consumed = bool(a.get('is_processed')) and not context.error_text


@when('an order message for an unknown customer is delivered live to topic order_b2b')
def step_impl(context):
    deliver_message(context, unique('Unknown Partner'), [(1, 'Widget')], mode='live')


@given('an order message for that customer with {items} is delivered to topic order_b2b')
@when('an order message for that customer with {items} is delivered to topic order_b2b')
def step_impl(context, items):
    deliver_message(context, context.customer_name, items_of(items))


@when('the message is set back to not processed')
def step_impl(context):
    r = patch('OrderB2bMessage', context.blob_id, {'is_processed': False})
    assert r.status_code == 200, r.text


@when('the message error is cleared')
def step_impl(context):
    r = patch('OrderB2bMessage', context.blob_id, {'error_text': None})
    assert r.status_code == 200, r.text


@then('the message is processed')
def step_impl(context):
    assert context.consumed, f'message not processed: {context.error_text}'


@then('the message is kept unprocessed with an error')
def step_impl(context):
    blob = get_row('OrderB2bMessage', context.blob_id)
    assert not blob['is_processed'] and blob['error_text'], blob


# ---------- Kafka Publish ----------

def publish_count(context) -> int:
    text = scenario_log(context).read_text() if scenario_log(context).is_file() else ''
    return len(re.findall(r"publish_kafka_message: topic='order_shipping', key=\{'id': " + str(context.order_id) + r"\}", text))


@then('the order is published to order_shipping once')
def step_impl(context):
    time.sleep(0.5)
    count = publish_count(context)
    assert count == 1, f'order_shipping published {count} times (logic log), expected once'


@then('the order is not published to order_shipping')
def step_impl(context):
    time.sleep(0.5)
    assert publish_count(context) == 0, 'an unshipped order was published'


# ---------- Row-Level Security ----------

def sales_sees(context) -> bool:
    r = requests.get(f'{API}/Customer/', params={'filter[name]': context.customer_name}, headers=H('s1'))
    assert r.status_code == 200, r.text
    return len(r.json()['data']) == 1


@then('a sales user can see the customer')
def step_impl(context):
    assert sales_sees(context), 'sales cannot see the customer'


@then('a sales user cannot see the customer')
def step_impl(context):
    assert not sales_sees(context), 'sales can see the customer'


# ---------- Order Flow Dashboard ----------

FLOW = ['order_count', 'order_amount',
        'message_received_count', 'message_processed_count', 'message_rejected_count', 'message_pending_count',
        'request_received_count', 'request_processed_count', 'request_rejected_count', 'request_pending_count']


def day_totals(day: str) -> dict:
    row = get_row('DailyFlow', day) or {}
    return {k: num(row.get(k)) for k in FLOW}


def today() -> str:
    return datetime.date.today().isoformat()


@given("today's totals are noted")
def step_impl(context):
    begin(context)
    context.noted = {today(): day_totals(today()), '2001-01-01': day_totals('2001-01-01')}


def rose(context, day: str, column: str) -> Decimal:
    return day_totals(day)[column] - context.noted[day][column]


@then("day {day}'s order count rose by {n:d}")
def step_impl(context, day, n):
    assert rose(context, day, 'order_count') == n


@then("today's order count rose by {n:d}")
def step_impl(context, n):
    actual = rose(context, today(), 'order_count')
    assert actual == n, f'order count rose by {actual}, expected {n}'


@then("today's order amount rose by {n:d}")
def step_impl(context, n):
    actual = rose(context, today(), 'order_amount')
    assert actual == n, f'order amount rose by {actual}, expected {n}'


@then("today's {kind} counts rose by received {r:d}, processed {p:d}, rejected {x:d}, pending {w:d}")
def step_impl(context, kind, r, p, x, w):
    time.sleep(0.3)
    actual = [rose(context, today(), f'{kind}_{c}_count') for c in ('received', 'processed', 'rejected', 'pending')]
    assert actual == [r, p, x, w], f'{kind} counts rose by {actual}, expected {[r, p, x, w]}'


@then('the dashboard charts answer')
def step_impl(context):
    r = requests.get(f'{BASE}/dashboard', headers=H())
    assert r.status_code == 200, r.text
    for chart in ('orders', 'order_amount', 'messages', 'requests'):
        r = requests.get(f'{BASE}/chart_graphics/{chart}', headers=H())
        assert r.status_code == 200, f'{chart}: {r.status_code}'
        dates = set(re.findall(r'"Day": "(\d\d-\d\d)"', r.text))   # the chart labels days MM-DD
        assert len(dates) >= 30, f'{chart}: {len(dates)} days charted'
