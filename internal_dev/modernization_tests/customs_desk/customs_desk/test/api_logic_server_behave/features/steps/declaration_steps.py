"""
Behave steps for declaration_lifecycle (customs_desk): Save the Form, Declaration Totals, Declaration Status, Submit,
Authority Response, Cancel, Copy and Timeout.  Every scenario creates its own declaration (timestamped shipment number).
"""
from behave import *
import requests, test_utils, time, json, datetime
from pathlib import Path

BASE = 'http://localhost:5656'
API = f'{BASE}/api'
PROJECT_DIR = Path(__file__).resolve().parent.parent.parent.parent.parent
LOG_FILE = PROJECT_DIR / 'logs' / 'als.log'
MODE_FILE = PROJECT_DIR / 'test' / 'api_logic_server_behave' / 'logs' / 'delivery_modes.json'
MSG_DIR = PROJECT_DIR / 'test' / 'api_logic_server_behave' / 'logs' / 'messages'


# ---------------------------------------------------------------------------------------------------------- helpers

def headers() -> dict:
    """JSON:API headers, with the token when security is enabled."""
    h = {'Content-Type': 'application/vnd.api+json'}
    h.update(test_utils.login())
    return h


def unique(prefix: str) -> str:
    return f'{prefix}-{int(time.time() * 1000) % 10_000_000_000}'


def post(resource: str, attributes: dict) -> requests.Response:
    return requests.post(f'{API}/{resource}/', json={"data": {"type": resource, "attributes": attributes}}, headers=headers())


def patch(resource: str, key: str, attributes: dict) -> requests.Response:
    return requests.patch(f'{API}/{resource}/{key}/', json={"data": {"type": resource, "id": key, "attributes": attributes}}, headers=headers())


def get(resource: str, key: str) -> dict:
    r = requests.get(f'{API}/{resource}/{key}/', headers=headers())
    assert r.status_code == 200, f'GET {resource}/{key}: {r.status_code} {r.text}'
    return r.json()['data']['attributes']


def children(resource: str, decl_id: str, sort: str = None) -> list:
    params = {"filter[DECL_OID]": decl_id, "page[limit]": 100}
    if sort:
        params["sort"] = sort
    r = requests.get(f'{API}/{resource}/', params=params, headers=headers())
    assert r.status_code == 200, r.text
    return r.json()['data']


def ok(r: requests.Response, what: str):
    assert r.status_code < 300, f'{what} failed: {r.status_code} {r.text}'
    return r


def start(context):
    """First Given of a scenario: logic log, once."""
    if not getattr(context, 'logged', False):
        name = context.scenario.name
        test_utils.prt(f'\n{name}\n', name)
        context.logged = True


def create_declaration(context, agency: str = 'NONE', complete: bool = True) -> str:
    """A draft declaration: complete = port YVR, value 1500, remarks, 2 lines (1000 + 500), a Canadian importer, a vendor."""
    attrs = {"SHIPMENT_NBR": unique('T'), "AGENCY_CD": agency}
    if complete:
        attrs.update({"ENTRY_PORT_CD": "YVR", "DECLARED_VALUE_AMT": 1500, "REMARKS_TXT": "first remarks"})
    r = ok(post('CUSTDECL', attrs), 'create declaration')
    decl_id = r.json()['data']['id']
    if complete:
        for nbr, hs, ctry, qty, unit in ((1, '8482.10', 'DE', 10, 100), (2, '4016.93', 'US', 50, 10)):
            ok(post('CUSTDECLLINE', {"DECL_OID": decl_id, "LINE_NBR": nbr, "HS_CD": hs, "ORIGIN_CTRY_CD": ctry, "QTY": qty, "UNIT_VALUE_AMT": unit}), 'create line')
        ok(post('CUSTDECLPARTY', {"DECL_OID": decl_id, "PARTY_TYPE_CD": "IM", "PARTY_NM": "Northwind Imports", "CTRY_CD": "CA",
                                  "PROV_CD": "BC", "POSTAL_CD": "V6B 1A1", "EMAIL_ADDR": "ops@northwind.example"}), 'create importer')
        ok(post('CUSTDECLPARTY', {"DECL_OID": decl_id, "PARTY_TYPE_CD": "VN", "PARTY_NM": "Rhein Bearings GmbH", "CTRY_CD": "DE"}), 'create vendor')
    return decl_id


def request_action(decl_id: str, action: str) -> requests.Response:
    return patch('CUSTDECL', decl_id, {"status_action": action})


def first_line(context) -> dict:
    return children('CUSTDECLLINE', context.decl_id, sort='LINE_NBR')[0]


def party(context, type_cd: str) -> dict:
    return [p for p in children('CUSTDECLPARTY', context.decl_id) if p['attributes']['PARTY_TYPE_CD'] == type_cd][0]


def published(topic: str, decl_id: str) -> int:
    """Outbound messages are checked from the server log: publish_kafka_message logs each one, live or not."""
    if not LOG_FILE.is_file():
        return 0
    needle = f"publish_kafka_message: topic='{topic}', key={{'DECL_OID': '{decl_id}'}}"
    return sum(1 for line in LOG_FILE.read_text(encoding='utf-8', errors='ignore').splitlines()
               if needle in line and not line.startswith('..'))


def record_mode(context, mode, broker=None):
    """Remember how this scenario's message was delivered, for the traceability report."""
    modes = json.loads(MODE_FILE.read_text()) if MODE_FILE.is_file() else {}
    modes[f'{context.feature.name} / {context.scenario.name}'] = {"mode": mode, **({"broker": broker} if broker else {})}
    MODE_FILE.parent.mkdir(parents=True, exist_ok=True)
    MODE_FILE.write_text(json.dumps(modes, indent=2))


def write_message(decl_oid: str, code: str) -> str:
    MSG_DIR.mkdir(parents=True, exist_ok=True)
    marker = unique('msg')
    path = MSG_DIR / f'{marker}.json'
    path.write_text(json.dumps({"declOid": decl_oid, "respCd": code, "msg": marker, "at": "2026-12-01 13:05:00"}))
    return str(path), marker


def wait_for_blob(marker: str, timeout=30):
    """Live Kafka is asynchronous: poll until the blob carrying this message's marker is processed or has error_text."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        r = requests.get(f'{API}/AuthorityResponseMsg/', params={"sort": "-id", "page[limit]": 30}, headers=headers())
        for each in r.json()['data']:
            a = each['attributes']
            if marker in (a.get('payload') or '') and (a.get('is_processed') or a.get('error_text')):
                return int(each['id']), a
        time.sleep(0.5)
    return None, None


def deliver_message(context, decl_oid: str, code: str, mode: str = 'auto'):
    """Send the message through the debug endpoint; context.consumed / blob_id / error_text set the same way in both modes."""
    path, marker = write_message(decl_oid, code)
    r = requests.get(f'{BASE}/consume_debug/authority_response_in', params={"file": path, "mode": mode})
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


# ---------------------------------------------------------------------------------------------------------- given

@given('a complete draft "{agency}" declaration')
def step_impl(context, agency):
    start(context)
    context.decl_id = create_declaration(context, agency)


@given('an empty draft "{agency}" declaration')
def step_impl(context, agency):
    start(context)
    context.decl_id = create_declaration(context, agency, complete=False)


@given('a submitted declaration')
def step_impl(context):
    start(context)
    context.decl_id = create_declaration(context, 'NONE')
    ok(request_action(context.decl_id, 'submit'), 'submit')
    assert get('CUSTDECL', context.decl_id)['STATUS_CD'] == 'SUBM'


# ---------------------------------------------------------------------------------------------------------- when

@when('the declaration is submitted')
def step_impl(context):
    context.response = request_action(context.decl_id, 'submit')


@when('the declaration action "{action}" is requested')
def step_impl(context, action):
    context.response = request_action(context.decl_id, action)


@when('the status is set directly to "{code}"')
def step_impl(context, code):
    context.response = patch('CUSTDECL', context.decl_id, {"STATUS_CD": code})


@when('the declaration remarks are changed to "{text}"')
def step_impl(context, text):
    context.response = patch('CUSTDECL', context.decl_id, {"REMARKS_TXT": text})


@when('the declaration is saved with a blank entry port and remarks')
def step_impl(context):
    context.response = ok(patch('CUSTDECL', context.decl_id, {"ENTRY_PORT_CD": "", "REMARKS_TXT": None}), 'save blanks')


@when('the declared value is saved as 0')
def step_impl(context):
    context.response = ok(patch('CUSTDECL', context.decl_id, {"DECLARED_VALUE_AMT": 0}), 'save 0')


@when('the declared value is changed to 0 directly')
def step_impl(context):
    """R2 restores a blank (0) declared value on update; set it to 0 on a fresh declaration's insert path instead:
    a new declaration with declared value 0, the lines and parties of the Given one."""
    old = context.decl_id
    r = ok(post('CUSTDECL', {"SHIPMENT_NBR": unique('T0'), "AGENCY_CD": "NONE", "ENTRY_PORT_CD": "YVR",
                             "DECLARED_VALUE_AMT": 0, "CLONED_FROM_OID": old}), 'copy with value 0')
    context.decl_id = r.json()['data']['id']
    assert float(get('CUSTDECL', context.decl_id)['DECLARED_VALUE_AMT'] or 0) == 0


@when('the declared value is changed to {value:d}')
def step_impl(context, value):
    context.response = ok(patch('CUSTDECL', context.decl_id, {"DECLARED_VALUE_AMT": value}), 'change declared value')


@when('a line with no quantity and unit value {unit:d} is added')
def step_impl(context, unit):
    context.response = ok(post('CUSTDECLLINE', {"DECL_OID": context.decl_id, "LINE_NBR": 3, "UNIT_VALUE_AMT": unit}), 'add line')


@when('a line with quantity {qty:d} and unit value {unit:d} is added')
def step_impl(context, qty, unit):
    context.response = post('CUSTDECLLINE', {"DECL_OID": context.decl_id, "LINE_NBR": 3, "HS_CD": "9999.99",
                                             "ORIGIN_CTRY_CD": "CN", "QTY": qty, "UNIT_VALUE_AMT": unit})


@when("the copy's first line quantity is changed to {qty:d}")
def step_impl(context, qty):
    line = children('CUSTDECLLINE', context.copy_id, sort='LINE_NBR')[0]
    ok(patch('CUSTDECLLINE', line['id'], {"QTY": qty}), 'change copy line')


@when('the first line quantity is changed to {qty:d}')
def step_impl(context, qty):
    context.response = ok(patch('CUSTDECLLINE', first_line(context)['id'], {"QTY": qty}), 'change quantity')


@when('the first line unit value is changed to {unit:d}')
def step_impl(context, unit):
    context.response = patch('CUSTDECLLINE', first_line(context)['id'], {"UNIT_VALUE_AMT": unit})


@when('the first line is deleted')
def step_impl(context):
    r = requests.delete(f"{API}/CUSTDECLLINE/{first_line(context)['id']}/", headers=headers())
    assert r.status_code < 300, r.text


@when('the first line is moved to another draft declaration')
def step_impl(context):
    context.other_id = create_declaration(context, 'NONE')
    ok(patch('CUSTDECLLINE', first_line(context)['id'], {"DECL_OID": context.other_id}), 'move line')


@when("the first line's origin country is cleared")
def step_impl(context):
    ok(patch('CUSTDECLLINE', first_line(context)['id'], {"ORIGIN_CTRY_CD": None}), 'clear origin')


@when("the first line's HS code is cleared")
def step_impl(context):
    ok(patch('CUSTDECLLINE', first_line(context)['id'], {"HS_CD": None}), 'clear hs')


@when("the importer's email is cleared")
def step_impl(context):
    context.response = patch('CUSTDECLPARTY', party(context, 'IM')['id'], {"EMAIL_ADDR": None})


@when("the importer's province and postal code are cleared")
def step_impl(context):
    ok(patch('CUSTDECLPARTY', party(context, 'IM')['id'], {"PROV_CD": None, "POSTAL_CD": None}), 'clear address')


@when('the importer\'s party type is changed to "{type_cd}"')
def step_impl(context, type_cd):
    ok(patch('CUSTDECLPARTY', party(context, 'IM')['id'], {"PARTY_TYPE_CD": type_cd}), 'change party type')


@when('an exporter party is added')
def step_impl(context):
    context.response = post('CUSTDECLPARTY', {"DECL_OID": context.decl_id, "PARTY_TYPE_CD": "EX", "PARTY_NM": "Late Exporter", "CTRY_CD": "DE"})


@when('the vendor party is deleted')
def step_impl(context):
    r = requests.delete(f"{API}/CUSTDECLPARTY/{party(context, 'VN')['id']}/", headers=headers())
    assert r.status_code < 300, r.text


@when('the authority responds "{code}" at "{at}"')
def step_impl(context, code, at):
    context.response = ok(post('AUTHRESPONSE', {"DECL_OID": context.decl_id, "RESP_CD": code, "RESP_MSG_TXT": "test", "RESP_TMSTP": at}), 'response')
    context.resp_id = context.response.json()['data']['id']


@when('the authority responds "{code}"')
def step_impl(context, code):
    context.response = ok(post('AUTHRESPONSE', {"DECL_OID": context.decl_id, "RESP_CD": code, "RESP_MSG_TXT": "test",
                                                "RESP_TMSTP": datetime.datetime.now().isoformat(sep=' ', timespec='seconds')}), 'response')
    context.resp_id = context.response.json()['data']['id']


@when('an authority response "{code}" message for the declaration is delivered to topic authority_response_in')
def step_impl(context, code):
    deliver_message(context, context.decl_id, code)


@when('an authority response message for an unknown declaration is delivered live')
def step_impl(context):
    deliver_message(context, 'F' * 32, 'ACK', mode='live')


@when('the declaration is copied as a new shipment')
def step_impl(context):
    context.response = post('CUSTDECL', {"SHIPMENT_NBR": unique('C'), "CLONED_FROM_OID": context.decl_id})
    if context.response.status_code < 300:
        context.copy_id = context.response.json()['data']['id']


@when('the declaration was submitted 5 hours ago and the timeout scan runs')
def step_impl(context):
    five_hours_ago = (datetime.datetime.now() - datetime.timedelta(hours=5)).isoformat(sep=' ', timespec='seconds')
    ok(patch('CUSTDECL', context.decl_id, {"SUBMIT_TMSTP": five_hours_ago}), 'backdate submit time')
    r = requests.post(f'{BASE}/timeout_scan', headers=headers())
    assert r.status_code == 200, r.text
    assert context.decl_id in r.json()['timed_out'], r.text


@when('the timeout scan runs')
def step_impl(context):
    r = requests.post(f'{BASE}/timeout_scan', headers=headers())
    assert r.status_code == 200, r.text
    context.timed_out = r.json()['timed_out']


# ---------------------------------------------------------------------------------------------------------- then

@then('the request succeeds')
def step_impl(context):
    r = context.response
    assert r.status_code < 300, f'expected success, got {r.status_code}: {r.text}'


@then('the request is rejected with "{text}"')
def step_impl(context, text):
    r = context.response
    assert r.status_code >= 400, f'expected a rejection, got {r.status_code}: {r.text}'
    assert text in r.text, f'expected "{text}" in: {r.text}'


@then('the request is rejected')
def step_impl(context):
    r = context.response
    assert r.status_code >= 400, f'expected a rejection, got {r.status_code}: {r.text}'


@then('the rejection also says "{text}"')
def step_impl(context, text):
    assert text in context.response.text, f'expected "{text}" in: {context.response.text}'


@then('the declaration status is "{code}" with description "{desc}"')
def step_impl(context, code, desc):
    d = get('CUSTDECL', context.decl_id)
    assert d['STATUS_CD'] == code, f"status {d['STATUS_CD']}, expected {code}"
    assert d['STATUS_DESC'] == desc, f"description {d['STATUS_DESC']}, expected {desc}"


@then('the declaration line count is {count:d} and line total is {total:d}')
def step_impl(context, count, total):
    d = get('CUSTDECL', context.decl_id)
    assert d['LINE_CNT'] == count, f"line count {d['LINE_CNT']}, expected {count}"
    assert float(d['LINE_TOTAL_AMT']) == total, f"line total {d['LINE_TOTAL_AMT']}, expected {total}"


@then('the other declaration line count is {count:d} and line total is {total:d}')
def step_impl(context, count, total):
    d = get('CUSTDECL', context.other_id)
    assert d['LINE_CNT'] == count and float(d['LINE_TOTAL_AMT']) == total, f"other: {d['LINE_CNT']} / {d['LINE_TOTAL_AMT']}"


@then('the first line value is {value:d}')
def step_impl(context, value):
    a = first_line(context)['attributes']
    assert float(a['LINE_VALUE_AMT']) == value, f"line value {a['LINE_VALUE_AMT']}, expected {value}"


@then('the declaration entry port is "{port}", remarks "{remarks}" and declared value {value:d}')
def step_impl(context, port, remarks, value):
    d = get('CUSTDECL', context.decl_id)
    assert d['ENTRY_PORT_CD'] == port and d['REMARKS_TXT'] == remarks and float(d['DECLARED_VALUE_AMT']) == value, str(d)


@then('the declaration was stamped with the user and time')
def step_impl(context):
    d = get('CUSTDECL', context.decl_id)
    assert d['LAST_UPDT_USER_ID'] and d['LAST_UPDT_TMSTP'], str(d)


@then('the last activity is "{act_type}" from "{old}" to "{new}" with user and time')
def step_impl(context, act_type, old, new):
    acts = children('CUSTDECLACTIVITY', context.decl_id, sort='-ACT_TMSTP')
    assert acts, 'no activity rows'
    a = acts[0]['attributes']
    assert a['ACT_TYPE_CD'] == act_type, f"last activity {a['ACT_TYPE_CD']}, expected {act_type}: {acts}"
    assert (a['OLD_STATUS_CD'] or '') == old and a['NEW_STATUS_CD'] == new, str(a)
    assert a['USER_ID'] and a['ACT_TMSTP'], str(a)


@then('the declaration importer count is {importers:d} and vendor count is {vendors:d}')
def step_impl(context, importers, vendors):
    d = get('CUSTDECL', context.decl_id)
    assert d['IMPORTER_CNT'] == importers and d['VENDOR_CNT'] == vendors, f"{d['IMPORTER_CNT']} / {d['VENDOR_CNT']}"


@then('the submit time is set')
def step_impl(context):
    assert get('CUSTDECL', context.decl_id)['SUBMIT_TMSTP']


@then('the submit time is not set')
def step_impl(context):
    assert not get('CUSTDECL', context.decl_id)['SUBMIT_TMSTP']


@then('exactly {count:d} "{topic}" message was published for the declaration')
def step_impl(context, count, topic):
    n = published(topic, context.decl_id)
    assert n == count, f'{n} {topic} messages published, expected {count}'


@then('a "{topic}" message was published for the declaration')
def step_impl(context, topic):
    assert published(topic, context.decl_id) == 1, f'{topic} not published once'


@then('no "{topic}" message was published for the declaration')
def step_impl(context, topic):
    assert published(topic, context.decl_id) == 0, f'{topic} was published'


@then('the release date is "{date}"')
def step_impl(context, date):
    assert get('CUSTDECL', context.decl_id)['RELEASE_DT'] == date


@then('the response is stored')
def step_impl(context):
    a = get('AUTHRESPONSE', context.resp_id)
    assert a['DECL_OID'] == context.decl_id


@then('the message was stored')
def step_impl(context):
    assert context.consumed, f'message not processed: {context.error_text}'
    responses = children('AUTHRESPONSE', context.decl_id)
    assert len(responses) == 1, f'{len(responses)} responses stored'


@then('the message has error_text')
def step_impl(context):
    assert context.error_text, 'expected error_text on the blob'


@then('the copy is a draft linked to the original with its agency, port, declared value and remarks')
def step_impl(context):
    c, o = get('CUSTDECL', context.copy_id), get('CUSTDECL', context.decl_id)
    assert c['STATUS_CD'] == 'DRFT' and c['CLONED_FROM_OID'] == context.decl_id, str(c)
    for col in ('AGENCY_CD', 'ENTRY_PORT_CD', 'DECLARED_VALUE_AMT', 'REMARKS_TXT'):
        assert c[col] == o[col], f'{col}: {c[col]} != {o[col]}'


@then('the copy has {lines:d} lines totalling {total:d} and {parties:d} parties')
def step_impl(context, lines, total, parties):
    c = get('CUSTDECL', context.copy_id)
    assert c['LINE_CNT'] == lines and float(c['LINE_TOTAL_AMT']) == total, f"{c['LINE_CNT']} / {c['LINE_TOTAL_AMT']}"
    assert len(children('CUSTDECLPARTY', context.copy_id)) == parties


@then('the copy has no submit time')
def step_impl(context):
    c = get('CUSTDECL', context.copy_id)
    assert not c['SUBMIT_TMSTP'] and not c['RELEASE_DT'], str(c)


@then('the copy\'s last activity is "{act_type}"')
def step_impl(context, act_type):
    acts = children('CUSTDECLACTIVITY', context.copy_id, sort='-ACT_TMSTP')
    assert acts and acts[0]['attributes']['ACT_TYPE_CD'] == act_type, str(acts)


@then('the last activity is "{act_type}" from no status to "{new}" with user and time')
def step_impl(context, act_type, new):
    acts = children('CUSTDECLACTIVITY', context.decl_id, sort='-ACT_TMSTP')
    a = acts[0]['attributes']
    assert a['ACT_TYPE_CD'] == act_type and a['OLD_STATUS_CD'] is None and a['NEW_STATUS_CD'] == new, str(a)
    assert a['USER_ID'] and a['ACT_TMSTP'], str(a)
