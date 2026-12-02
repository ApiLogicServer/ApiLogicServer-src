"""
Steps for the order_entry features: Item Pricing, Order Total, Check Credit, Shipping Message, B2B Order Intake, Security.

Every scenario creates fresh, timestamped customers (and products), so the tests repeat on any database state.
Regex step matcher: each pattern is anchored, so no step can match another's text.
"""
from behave import *
import requests, test_utils, time, json
from datetime import date
from pathlib import Path

use_step_matcher("re")

BASE = 'http://localhost:5656'
PROJECT_DIR = Path(__file__).parent.parent.parent.parent.parent
LOGS = PROJECT_DIR / 'test' / 'api_logic_server_behave' / 'logs'
MODE_FILE = LOGS / 'delivery_modes.json'
JSONAPI = {'Content-Type': 'application/vnd.api+json'}
_headers = {}


def headers(user: str = 'admin') -> dict:
    """Auth header for user (cached), plus the JSON:API content type."""
    if user not in _headers:
        _headers[user] = test_utils.login(user)
    return {**_headers[user], **JSONAPI}


def log_scenario(context):
    """Logic log: once per scenario, before its first API call."""
    if not getattr(context, 'logged', False):
        test_utils.prt(f'\n{context.scenario.name}\n', context.scenario.name)
        context.logged = True


def track(context, r):
    """Remember the last response; a scenario's step is 'accepted' only when every request in it was."""
    context.last = r
    context.last_ok = getattr(context, 'last_ok', True) and r.status_code < 300
    return r


def post(context, type_, attrs):
    r = requests.post(f'{BASE}/api/{type_}/', json={"data": {"type": type_, "attributes": attrs}}, headers=headers())
    return track(context, r)


def patch(context, type_, id_, attrs):
    r = requests.patch(f'{BASE}/api/{type_}/{id_}/', json={"data": {"type": type_, "id": str(id_), "attributes": attrs}},
                       headers=headers())
    return track(context, r)


def delete(context, type_, id_):
    return track(context, requests.delete(f'{BASE}/api/{type_}/{id_}/', headers=headers()))


def get(type_, id_) -> dict:
    r = requests.get(f'{BASE}/api/{type_}/{id_}/', headers=headers())
    assert r.status_code == 200, f'GET {type_} {id_}: {r.status_code} {r.text}'
    return r.json()['data']['attributes']


def product_id(name: str) -> int:
    r = requests.get(f'{BASE}/api/Product/', params={"filter[name]": name}, headers=headers())
    return int(r.json()['data'][0]['id'])


def customer(context, alias):
    return context.customers[alias]


def create_order(context, alias, lines, attrs=None) -> dict:
    """Order for the customer, then one Item per (quantity, product id, product name); returns the order record."""
    context.last_ok = True
    r = post(context, 'Order', {"customer_id": customer(context, alias)['id'], "notes": "test", **(attrs or {})})
    assert r.status_code < 300, f'order not created: {r.text}'
    order = {"id": int(r.json()['data']['id']), "items": []}
    for qty, pid, pname in lines:
        r = post(context, 'Item', {"order_id": order['id'], "product_id": pid, "quantity": qty})
        if r.status_code < 300:
            order['items'].append({"id": int(r.json()['data']['id']), "product": pname})
    return order


def orders_of(alias_name: str) -> list:
    r = requests.get(f'{BASE}/api/Order/', params={"filter[customer_id]": alias_name}, headers=headers())
    return r.json()['data']


def shipping_messages(order_id) -> list:
    r = requests.get(f'{BASE}/kafka_log')
    return [m for m in r.json() if m['key'] == str(order_id)]


# ---------- Given ----------

@step(r'a new customer "(?P<alias>[^"]+)" with credit limit (?P<limit>\d+)')
def step_impl(context, alias, limit):
    log_scenario(context)
    context.customers = getattr(context, 'customers', {})
    name = f'{alias} {int(time.time() * 1000)}'
    r = post(context, 'Customer', {"name": name, "credit_limit": int(limit)})
    assert r.status_code < 300, r.text
    context.customers[alias] = {"id": int(r.json()['data']['id']), "name": name}


@step(r'a new customer "(?P<alias>[^"]+)" with no credit limit')
def step_impl(context, alias):
    log_scenario(context)
    context.customers = getattr(context, 'customers', {})
    name = f'{alias} {int(time.time() * 1000)}'
    r = post(context, 'Customer', {"name": name})
    assert r.status_code < 300, r.text
    context.customers[alias] = {"id": int(r.json()['data']['id']), "name": name}


@step(r'a new product priced (?P<price>\d+)')
def step_impl(context, price):
    log_scenario(context)
    r = post(context, 'Product', {"name": f'Test product {int(time.time() * 1000)}', "unit_price": int(price)})
    assert r.status_code < 300, r.text
    context.new_product = int(r.json()['data']['id'])


@step(r'an order for "(?P<alias>[^"]+)" is created with (?P<q1>\d+) (?P<p1>\w+) and (?P<q2>\d+) (?P<p2>\w+)')
def step_impl(context, alias, q1, p1, q2, p2):
    context.order = create_order(context, alias, [(int(q1), product_id(p1), p1), (int(q2), product_id(p2), p2)])


@step(r'an order for "(?P<alias>[^"]+)" is created with (?P<q>\d+) of the new product')
def step_impl(context, alias, q):
    context.order = create_order(context, alias, [(int(q), context.new_product, 'new product')])


@step(r'an order for "(?P<alias>[^"]+)" is created with (?P<q>\d+) (?P<p>\w+)')
def step_impl(context, alias, q, p):
    context.order = create_order(context, alias, [(int(q), product_id(p), p)])


@step(r'an order for "(?P<alias>[^"]+)" is created already shipped')
def step_impl(context, alias):
    context.order = create_order(context, alias, [], {"date_shipped": str(date.today())})


@step(r'a second order for "(?P<alias>[^"]+)" is created with (?P<q>\d+) (?P<p>\w+)')
def step_impl(context, alias, q, p):
    context.order2 = create_order(context, alias, [(int(q), product_id(p), p)])


# ---------- When: changes through the REST API ----------

@step(r"the item's product is changed to (?P<p>\w+)")
def step_impl(context, p):
    patch(context, 'Item', context.order['items'][0]['id'], {"product_id": product_id(p)})


@step(r"the new product's price is changed to (?P<price>\d+)")
def step_impl(context, price):
    patch(context, 'Product', context.new_product, {"unit_price": int(price)})


@step(r'the item quantity is changed to (?P<q>\d+)')
def step_impl(context, q):
    patch(context, 'Item', context.order['items'][0]['id'], {"quantity": int(q)})


@step(r'the (?P<p>\w+) item is deleted')
def step_impl(context, p):
    item = [i for i in context.order['items'] if i['product'] == p][0]
    delete(context, 'Item', item['id'])


@step(r'the (?P<p>\w+) item is moved to the second order')
def step_impl(context, p):
    item = [i for i in context.order['items'] if i['product'] == p][0]
    patch(context, 'Item', item['id'], {"order_id": context.order2['id']})


@step(r'the order is deleted')
def step_impl(context):
    delete(context, 'Order', context.order['id'])


@step(r'an order is created for a customer that does not exist')
def step_impl(context):
    post(context, 'Order', {"customer_id": 999999999, "notes": "no such customer"})


@step(r'a supplier link is added for the new product')
def step_impl(context):
    r = post(context, 'ProductSupplier', {"product_id": context.new_product, "supplier_id": 1, "unit_cost": 5})
    context.product_supplier = int(r.json()['data']['id'])


@step(r'the supplier link is deleted')
def step_impl(context):
    delete(context, 'ProductSupplier', context.product_supplier)


@step(r'the credit limit of "(?P<alias>[^"]+)" is changed to (?P<limit>\d+)')
def step_impl(context, alias, limit):
    patch(context, 'Customer', customer(context, alias)['id'], {"credit_limit": int(limit)})


@step(r'the order is shipped')
def step_impl(context):
    patch(context, 'Order', context.order['id'], {"date_shipped": str(date.today())})


@step(r'the order is unshipped')
def step_impl(context):
    patch(context, 'Order', context.order['id'], {"date_shipped": None})


@step(r'the ship date is changed to another date')
def step_impl(context):
    patch(context, 'Order', context.order['id'], {"date_shipped": "2030-01-01"})


@step(r'the order notes are changed')
def step_impl(context):
    patch(context, 'Order', context.order['id'], {"notes": "changed"})


@step(r'the order is moved to "(?P<alias>[^"]+)"')
def step_impl(context, alias):
    patch(context, 'Order', context.order['id'], {"customer_id": customer(context, alias)['id']})


@step(r'an item with quantity 0 is added to the order')
def step_impl(context):
    post(context, 'Item', {"order_id": context.order['id'], "product_id": product_id('Widget'), "quantity": 0})


# ---------- When: B2B ----------

def post_b2b(context, body, with_token=True):
    hdrs = {**test_utils.login('admin'), 'Content-Type': 'application/json'} if with_token else {'Content-Type': 'application/json'}
    context.b2b = requests.post(f'{BASE}/OrderB2B', json=body, headers=hdrs)
    if context.b2b.status_code == 201:
        context.order = {"id": context.b2b.json()['order_id'], "items": []}


@step(r'a partner order for "(?P<alias>[^"]+)" with (?P<q1>\d+) (?P<p1>\w+) and (?P<q2>\d+) (?P<p2>\w+) is posted')
def step_impl(context, alias, q1, p1, q2, p2):
    post_b2b(context, {"Account": customer(context, alias)['name'], "Notes": "B2B test",
                       "Items": [{"Name": p1, "QuantityOrdered": int(q1)}, {"Name": p2, "QuantityOrdered": int(q2)}]})


@step(r'a partner order for an unknown account is posted')
def step_impl(context):
    post_b2b(context, {"Account": f'Nobody {int(time.time() * 1000)}', "Items": [{"Name": "Widget", "QuantityOrdered": 1}]})


@step(r'a partner order for "(?P<alias>[^"]+)" with no Items is posted')
def step_impl(context, alias):
    post_b2b(context, {"Account": customer(context, alias)['name'], "Items": []})


@step(r'a partner order for "(?P<alias>[^"]+)" with an unknown product is posted')
def step_impl(context, alias):
    post_b2b(context, {"Account": customer(context, alias)['name'], "Items": [{"Name": "No such product", "QuantityOrdered": 1}]})


@step(r'a partner order for "(?P<alias>[^"]+)" with quantity 0 is posted')
def step_impl(context, alias):
    post_b2b(context, {"Account": customer(context, alias)['name'], "Items": [{"Name": "Widget", "QuantityOrdered": 0}]})


@step(r'a partner order for "(?P<alias>[^"]+)" is posted without a token')
def step_impl(context, alias):
    post_b2b(context, {"Account": customer(context, alias)['name'], "Items": [{"Name": "Widget", "QuantityOrdered": 1}]},
             with_token=False)


# ---------- When: Kafka subscribe (mode-aware, testing.md Step 1d) ----------

def record_mode(context, mode, broker=None):
    """Remember how this scenario's message was delivered, for the traceability report."""
    modes = json.loads(MODE_FILE.read_text()) if MODE_FILE.is_file() else {}
    modes[f'{context.feature.name} / {context.scenario.name}'] = {"mode": mode, **({"broker": broker} if broker else {})}
    MODE_FILE.parent.mkdir(parents=True, exist_ok=True)
    MODE_FILE.write_text(json.dumps(modes, indent=2))


def write_message(account, items) -> str:
    """The message as a file the server can read; returns its path relative to the project root."""
    path = LOGS / f'b2b_msg_{int(time.time() * 1000)}.json'
    path.write_text(json.dumps({"Account": account, "Notes": "Kafka test", "Items": items}))
    return str(path.relative_to(PROJECT_DIR))


def wait_for_blob(account, timeout=30):
    """Live Kafka is asynchronous: poll until the blob for this (unique) account is processed or has error_text."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        r = requests.get(f'{BASE}/api/OrderB2bMessage/', params={"sort": "-id", "page[limit]": 30}, headers=headers())
        for each in r.json()['data']:
            a = each['attributes']
            if account in (a.get('payload') or '') and (a.get('is_processed') or a.get('error_text')):
                return int(each['id']), a
        time.sleep(0.5)
    return None, None


def deliver_message(context, account, items, mode='auto'):
    """Send the message through the debug endpoint; set context.consumed / blob_id / error_text the same way for both modes."""
    r = requests.get(f'{BASE}/consume_debug/order_b2b', params={"file": write_message(account, items), "mode": mode})
    body = r.json()
    context.consumed, context.blob_id, context.error_text = False, None, None
    if r.status_code == 409:                            # live required, not available: NOT VERIFIED, not failed
        context.scenario.skip(body.get('error', 'live Kafka is not available'))
        return
    record_mode(context, body['mode'], body.get('broker'))
    if body['mode'] == 'simulated':
        context.consumed, context.blob_id, context.error_text = bool(body.get('success')), body.get('blob_id'), body.get('error')
        return
    assert body.get('published'), f'live publish failed: {r.text}'
    context.blob_id, a = wait_for_blob(account)
    assert context.blob_id, f'no processed blob for {account} within 30 s - server started after Kafka, with KAFKA_SERVER set?'
    context.error_text = a.get('error_text')
    context.consumed = bool(a.get('is_processed')) and not context.error_text


@step(r'an inbound order message for "(?P<alias>[^"]+)" with (?P<q1>\d+) (?P<p1>\w+) and (?P<q2>\d+) (?P<p2>\w+) is delivered to topic order_b2b')
def step_impl(context, alias, q1, p1, q2, p2):
    deliver_message(context, customer(context, alias)['name'],
                    [{"Name": p1, "QuantityOrdered": int(q1)}, {"Name": p2, "QuantityOrdered": int(q2)}])


@step(r'an inbound order message for "(?P<alias>[^"]+)" with an unknown product is delivered live to topic order_b2b')
def step_impl(context, alias):
    deliver_message(context, customer(context, alias)['name'], [{"Name": "No such product", "QuantityOrdered": 1}], mode='live')


# ---------- When: security ----------

@step(r'customers are read without a token')
def step_impl(context):
    context.read = requests.get(f'{BASE}/api/Customer/')


@step(r'the health check is called without a token')
def step_impl(context):
    context.read = requests.get(f'{BASE}/health')


@step(r'sales user s1 reads the customers')
def step_impl(context):
    r = requests.get(f'{BASE}/api/Customer/', params={"page[limit]": 1000}, headers=headers('s1'))
    assert r.status_code == 200, r.text
    context.seen = [c['attributes']['name'] for c in r.json()['data']]


# ---------- Then ----------

@step(r'the item unit price is (?P<v>\d+)')
def step_impl(context, v):
    assert float(get('Item', context.order['items'][0]['id'])['unit_price']) == float(v)


@step(r'the item amount is (?P<v>\d+)')
def step_impl(context, v):
    assert float(get('Item', context.order['items'][0]['id'])['amount']) == float(v)


@step(r'the order total is (?P<v>\d+)')
def step_impl(context, v):
    total = get('Order', context.order['id'])['amount_total']
    assert float(total) == float(v), f'order total {total}, expected {v}'


@step(r'the second order total is (?P<v>\d+)')
def step_impl(context, v):
    assert float(get('Order', context.order2['id'])['amount_total']) == float(v)


@step(r'the balance of "(?P<alias>[^"]+)" is (?P<v>\d+)')
def step_impl(context, alias, v):
    balance = get('Customer', customer(context, alias)['id'])['balance']
    assert float(balance or 0) == float(v), f'balance {balance}, expected {v}'


@step(r'the credit limit of "(?P<alias>[^"]+)" is (?P<v>\d+)')
def step_impl(context, alias, v):
    assert float(get('Customer', customer(context, alias)['id'])['credit_limit']) == float(v)


@step(r'the order has no items left')
def step_impl(context):
    for item in context.order['items']:
        r = requests.get(f'{BASE}/api/Item/{item["id"]}/', headers=headers())
        assert r.status_code == 404, f'item {item["id"]} still exists'


@step(r'the request is rejected with "(?P<text>[^"]+)"')
def step_impl(context, text):
    assert context.last.status_code >= 400, f'expected a rejection, got {context.last.status_code}'
    assert text in context.last.text, f'"{text}" not in {context.last.text}'


@step(r'the last request is accepted')
def step_impl(context):
    assert context.last_ok, f'a request was rejected: {context.last.text}'


@step(r"the new product's supplier count is (?P<v>\d+)")
def step_impl(context, v):
    assert int(get('Product', context.new_product)['count_suppliers'] or 0) == int(v)


@step(r'(?P<n>\d+) order_shipping messages? (?:is|are) published for the order')
def step_impl(context, n):
    msgs = shipping_messages(context.order['id'])
    assert len(msgs) == int(n), f'{len(msgs)} messages for order {context.order["id"]}, expected {n}'
    context.messages = msgs


@step(r'the message has total 390, the customer name, and items Widget then Gadget')
def step_impl(context):
    m = context.messages[0]['message']
    assert m['order_id'] == context.order['id'] and m['total'] == 390.0, m
    assert m['customer_name'] == customer(context, 'Ann')['name'], m
    assert [i['product_name'] for i in m['items']] == ['Widget', 'Gadget'], m
    assert m['items'][1] == {"quantity": 2, "product_name": "Gadget", "unit_price": 150.0}, m


@step(r"the order's CreatedOn is today")
def step_impl(context):
    assert get('Order', context.order['id'])['CreatedOn'] == str(date.today())


@step(r'the post answers (?P<status>\d+) with "(?P<text>[^"]+)"')
def step_impl(context, status, text):
    assert context.b2b.status_code == int(status), f'{context.b2b.status_code}: {context.b2b.text}'
    assert text in context.b2b.text, context.b2b.text


@step(r'the post answers (?P<status>\d+)')
def step_impl(context, status):
    assert context.b2b.status_code == int(status), f'{context.b2b.status_code}: {context.b2b.text}'


@step(r'"(?P<alias>[^"]+)" has no orders')
def step_impl(context, alias):
    assert orders_of(customer(context, alias)['id']) == []


@step(r'"(?P<alias>[^"]+)" has 1 order with total (?P<v>\d+)')
def step_impl(context, alias, v):
    orders = orders_of(customer(context, alias)['id'])
    assert len(orders) == 1 and float(orders[0]['attributes']['amount_total']) == float(v), orders


@step(r'the message is consumed')
def step_impl(context):
    assert context.consumed, f'not consumed: {context.error_text}'


@step(r'the message blob is not processed and its error_text has "(?P<text>[^"]+)"')
def step_impl(context, text):
    a = get('OrderB2bMessage', context.blob_id)
    assert not a['is_processed'] and text in (a['error_text'] or ''), a


@step(r'the read answers (?P<status>\d+)')
def step_impl(context, status):
    assert context.read.status_code == int(status), context.read.status_code


@step(r'the sales user sees "(?P<alias>[^"]+)"')
def step_impl(context, alias):
    assert customer(context, alias)['name'] in context.seen


@step(r'the sales user does not see "(?P<alias>[^"]+)"')
def step_impl(context, alias):
    assert customer(context, alias)['name'] not in context.seen


use_step_matcher("parse")   # restore the default for step files loaded after this one
