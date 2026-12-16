"""
Steps for the declaration_lifecycle features: Save the Form, Declaration Totals, Declaration Status, Submit,
Authority Response, Cancel, Copy and Timeout.

Each scenario makes its own declarations (unique SHIPMENT_NBR), so scenarios do not depend on the seed data or on each
other. Authority responses go through the debug endpoint in auto mode (live through Kafka when a broker answers, else
simulated); the mode is recorded in logs/delivery_modes.json. Publishes are checked in logs/als.log.
"""
import json
import time
import datetime
from pathlib import Path
import requests
from behave import step, use_step_matcher
import test_utils

use_step_matcher("re")

HOST = "http://localhost:5656"
API = f"{HOST}/api"
HEADERS = {"Content-Type": "application/vnd.api+json"}
PROJECT_DIR = Path(__file__).resolve().parents[4]
LOGS = PROJECT_DIR / "test" / "api_logic_server_behave" / "logs"
MODE_FILE = LOGS / "delivery_modes.json"
ALS_LOG = PROJECT_DIR / "logs" / "als.log"
_counter = [0]


# ----- helpers --------------------------------------------------------------------------------------------------

def _none(value):
    return None if value in ("-", "") else value


def _start(context):
    """Once per scenario: log the scenario name to the server, and set up the scenario's names."""
    if getattr(context, "names", None) is None or getattr(context, "names_scenario", None) != context.scenario.name:
        context.names = {}
        context.names_scenario = context.scenario.name
        test_utils.prt(f"\n\n\n{context.scenario.name}\n", context.scenario.name)


def _shipment_nbr():
    _counter[0] += 1
    return f"T{datetime.datetime.now().strftime('%H%M%S%f')[:11]}{_counter[0]:03d}"[:20]


def _post(resource, attributes):
    return requests.post(f"{API}/{resource}/", headers=HEADERS,
                         data=json.dumps({"data": {"type": resource, "attributes": attributes}}))


def _patch(resource, key, attributes):
    return requests.patch(f"{API}/{resource}/{key}/", headers=HEADERS,
                          data=json.dumps({"data": {"type": resource, "id": key, "attributes": attributes}}))


def _get(resource, key):
    r = requests.get(f"{API}/{resource}/{key}/")
    assert r.status_code == 200, f"GET {resource}/{key}: {r.status_code} {r.text[:300]}"
    return r.json()["data"]["attributes"]


def _children(resource, decl_oid):
    r = requests.get(f"{API}/{resource}/", params={"filter[DECL_OID]": decl_oid, "page[limit]": 100})
    assert r.status_code == 200, r.text[:300]
    return r.json()["data"]


def _remember(context, response):
    context.response = response
    return response


def _decl(context, name):
    return context.names[name]


def _new_decl(context, name, agency, port, value):
    attributes = {"SHIPMENT_NBR": _shipment_nbr(), "AGENCY_CD": agency}
    if port is not None:
        attributes["ENTRY_PORT_CD"] = port
    if value is not None:
        attributes["DECLARED_VALUE_AMT"] = value
    r = _post("CUSTDECL", attributes)
    assert r.status_code == 201, f"create declaration: {r.status_code} {r.text[:400]}"
    context.names[name] = r.json()["data"]["id"]
    return context.names[name]


def _add_line(context, name, qty, unit_value, hs, origin):
    decl = _decl(context, name)
    line_nbr = len(_children("CUSTDECLLINE", decl)) + 1
    attributes = {"DECL_OID": decl, "LINE_NBR": line_nbr, "QTY": qty, "HS_CD": _none(hs), "ORIGIN_CTRY_CD": _none(origin)}
    if unit_value is not None:
        attributes["UNIT_VALUE_AMT"] = unit_value
    return _remember(context, _post("CUSTDECLLINE", attributes))


def _add_party(context, name, party_type, ctry="DE", prov=None, postal=None, email=None):
    attributes = {"DECL_OID": _decl(context, name), "PARTY_TYPE_CD": party_type,
                  "PARTY_NM": "Importer Co" if party_type == "IM" else "Vendor Co", "ADDR_LINE1_TXT": "1 Main St",
                  "CITY_NM": "City", "CTRY_CD": ctry, "PROV_CD": prov, "POSTAL_CD": postal, "EMAIL_ADDR": email}
    r = _remember(context, _post("CUSTDECLPARTY", attributes))
    assert r.status_code == 201, f"add party: {r.status_code} {r.text[:400]}"
    return r


def _first_line(context, name):
    lines = sorted(_children("CUSTDECLLINE", _decl(context, name)), key=lambda each: each["attributes"]["LINE_NBR"] or 0)
    assert lines, "the declaration has no lines"
    return lines[0]


def _party(context, name, party_type):
    parties = [each for each in _children("CUSTDECLPARTY", _decl(context, name))
               if each["attributes"]["PARTY_TYPE_CD"] == party_type]
    assert parties, f"no party of type {party_type}"
    return parties[0]


def _action(context, name, action):
    return _remember(context, _patch("CUSTDECL", _decl(context, name), {"status_action": action}))


def _record_mode(context, mode, broker=None):
    """Remember how this scenario's message was delivered, for the traceability report."""
    modes = json.loads(MODE_FILE.read_text()) if MODE_FILE.is_file() else {}
    modes[f"{context.feature.name} / {context.scenario.name}"] = {"mode": mode, **({"broker": broker} if broker else {})}
    LOGS.mkdir(parents=True, exist_ok=True)
    MODE_FILE.write_text(json.dumps(modes, indent=2))


def _send_response(context, decl_oid, code, at):
    """Send an authority response through the debug endpoint (auto mode); wait until its blob row is processed."""
    payload = {"declOid": decl_oid, "respCd": code, "msg": f"test {code}", "at": at}
    _counter[0] += 1
    file = LOGS / f"authority_response_{_counter[0]}_{int(time.time() * 1000)}.json"
    LOGS.mkdir(parents=True, exist_ok=True)
    file.write_text(json.dumps(payload))
    relative = file.relative_to(PROJECT_DIR).as_posix()
    r = requests.get(f"{HOST}/consume_debug/authority_response", params={"file": relative})
    body = r.json()
    _record_mode(context, body.get("mode"), body.get("broker"))
    context.response_mode = body.get("mode")
    context.response_body = body
    if body.get("mode") == "simulated":
        context.blob = {"is_processed": bool(body.get("success")), "error_text": body.get("error")}
        return
    assert body.get("success"), f"live publish failed: {body}"
    deadline = time.time() + 60
    while time.time() < deadline:
        rows = requests.get(f"{API}/AuthorityResponseMsg/", params={"sort": "-id", "page[limit]": 20}).json()["data"]
        mine = [each["attributes"] for each in rows if decl_oid in (each["attributes"].get("payload") or "")
                and f'"{code}"' in each["attributes"]["payload"] and f'"{at}"' in each["attributes"]["payload"]]
        if mine and (mine[0].get("is_processed") or mine[0].get("error_text")):
            context.blob = mine[0]
            return
        time.sleep(0.5)
    raise AssertionError(f"authority response {code} for {decl_oid} was not processed within 60 s")


def _publish_count(topic, key):
    if not ALS_LOG.is_file():
        return 0
    return ALS_LOG.read_text(errors="ignore").count(f"publish_kafka_message: topic='{topic}', key={{'DECL_OID': '{key}'}}")


def _set_timeout_hours(hours):
    r = _patch("SysConfig", "1", {"timeout_hours": hours})
    assert r.status_code == 200, f"set timeout_hours: {r.status_code} {r.text[:300]}"


# ----- Given ----------------------------------------------------------------------------------------------------

@step(r'a draft declaration "(?P<name>\w+)" for agency "(?P<agency>\w+)" with port "(?P<port>\w+)" and value (?P<value>[\d.]+)')
def step_draft(context, name, agency, port, value):
    _start(context)
    _new_decl(context, name, agency, port, float(value))


@step(r'an empty draft declaration "(?P<name>\w+)" for agency "(?P<agency>\w+)"')
def step_empty_draft(context, name, agency):
    _start(context)
    _new_decl(context, name, agency, None, None)


@step(r'a complete draft declaration "(?P<name>\w+)" for agency "(?P<agency>\w+)"')
def step_complete_draft(context, name, agency):
    _start(context)
    _new_decl(context, name, agency, "YVR", 1000)
    r = _add_line(context, name, 10, 100, "8482.10", "DE")
    assert r.status_code == 201, r.text[:400]
    _add_party(context, name, "IM", "DE", None, None, "importer@example.com")


@step(r'"(?P<name>\w+)" has been submitted')
def step_has_been_submitted(context, name):
    r = _action(context, name, "submit")
    assert r.status_code == 200, f"submit: {r.status_code} {r.text[:400]}"
    assert _get("CUSTDECL", _decl(context, name))["STATUS_CD"] == "SUBM"


@step(r'"(?P<name>\w+)" gets a line of quantity (?P<qty>\d+) at (?P<unit>[\d.]+) with HS "(?P<hs>[^"]*)" from "(?P<origin>[^"]*)"')
def step_given_line(context, name, qty, unit, hs, origin):
    r = _add_line(context, name, int(qty), float(unit), hs, origin)
    assert r.status_code == 201, r.text[:400]


@step(r'"(?P<name>\w+)" has an importer in "(?P<ctry>\w+)" with province "(?P<prov>[^"]*)", postal "(?P<postal>[^"]*)" and email "(?P<email>[^"]*)"')
def step_importer(context, name, ctry, prov, postal, email):
    _add_party(context, name, "IM", ctry, _none(prov), _none(postal), _none(email))


@step(r'"(?P<name>\w+)" has a vendor')
def step_vendor(context, name):
    _add_party(context, name, "VN", "KR")


@step(r'the timeout is (?P<hours>\d+) hours')
def step_timeout_hours(context, hours):
    _set_timeout_hours(int(hours))
    context.restore_timeout = True


# ----- When (also usable as Given / And) -------------------------------------------------------------------------

@step(r'"(?P<name>\w+)" is saved with (?P<column>[A-Z_]+) "(?P<value>[^"]*)"')
def step_save_column(context, name, column, value):
    _remember(context, _patch("CUSTDECL", _decl(context, name), {column: value}))


@step(r'"(?P<name>\w+)" is saved with blank ENTRY_PORT_CD, AGENCY_CD and REMARKS_TXT and value 0')
def step_save_blank(context, name):
    _remember(context, _patch("CUSTDECL", _decl(context, name),
                              {"ENTRY_PORT_CD": "", "AGENCY_CD": "", "REMARKS_TXT": "", "DECLARED_VALUE_AMT": 0}))


@step(r'"(?P<name>\w+)" is submitted')
def step_submit(context, name):
    _action(context, name, "submit")


@step(r'"(?P<name>\w+)" is cancelled')
def step_cancel(context, name):
    _action(context, name, "cancel")


@step(r'"(?P<name>\w+)" requests the timeout action')
def step_timeout_action(context, name):
    _action(context, name, "timeout")


@step(r'the first line of "(?P<name>\w+)" is changed to quantity (?P<qty>\d+)')
def step_line_qty(context, name, qty):
    _remember(context, _patch("CUSTDECLLINE", _first_line(context, name)["id"], {"QTY": int(qty)}))


@step(r'the first line of "(?P<name>\w+)" is changed to unit value (?P<unit>[\d.]+)')
def step_line_unit(context, name, unit):
    _remember(context, _patch("CUSTDECLLINE", _first_line(context, name)["id"], {"UNIT_VALUE_AMT": float(unit)}))


@step(r'the first line of "(?P<name>\w+)" is changed to origin "(?P<origin>\w+)"')
def step_line_origin(context, name, origin):
    r = _remember(context, _patch("CUSTDECLLINE", _first_line(context, name)["id"], {"ORIGIN_CTRY_CD": origin}))
    assert r.status_code == 200, r.text[:400]


@step(r'the first line of "(?P<name>\w+)" is changed to HS "(?P<hs>[^"]+)"')
def step_line_hs(context, name, hs):
    r = _remember(context, _patch("CUSTDECLLINE", _first_line(context, name)["id"], {"HS_CD": hs}))
    assert r.status_code == 200, r.text[:400]


@step(r'the first line of "(?P<name>\w+)" is deleted')
def step_line_delete(context, name):
    _remember(context, requests.delete(f"{API}/CUSTDECLLINE/{_first_line(context, name)['id']}/"))


@step(r'the first line of "(?P<name>\w+)" is moved to "(?P<other>\w+)"')
def step_line_move(context, name, other):
    r = _remember(context, _patch("CUSTDECLLINE", _first_line(context, name)["id"], {"DECL_OID": _decl(context, other)}))
    assert r.status_code == 200, r.text[:400]


@step(r'"(?P<name>\w+)" gets a line of quantity (?P<qty>\d+) with no unit value')
def step_line_no_unit(context, name, qty):
    r = _add_line(context, name, int(qty), None, "8482.10", "DE")
    assert r.status_code == 201, r.text[:400]


@step(r'the importer of "(?P<name>\w+)" is changed to (?P<what>email|postal|type) "(?P<value>[^"]+)"')
def step_importer_change(context, name, what, value):
    column = {"email": "EMAIL_ADDR", "postal": "POSTAL_CD", "type": "PARTY_TYPE_CD"}[what]
    _remember(context, _patch("CUSTDECLPARTY", _party(context, name, "IM")["id"], {column: value}))


@step(r'the (?P<which>importer|vendor) of "(?P<name>\w+)" is deleted')
def step_party_delete(context, name, which):
    party = _party(context, name, "IM" if which == "importer" else "VN")
    r = _remember(context, requests.delete(f"{API}/CUSTDECLPARTY/{party['id']}/"))
    assert r.status_code in (200, 204), r.text[:400]


@step(r'the vendor of "(?P<name>\w+)" is moved to "(?P<other>\w+)"')
def step_vendor_move(context, name, other):
    r = _remember(context, _patch("CUSTDECLPARTY", _party(context, name, "VN")["id"], {"DECL_OID": _decl(context, other)}))
    assert r.status_code == 200, r.text[:400]


@step(r'the authority sends "(?P<code>\w+)" for "(?P<name>\w+)" at "(?P<at>[^"]+)"')
def step_authority_sends(context, code, name, at):
    _send_response(context, _decl(context, name), code, at)


@step(r'the authority sends "(?P<code>\w+)" for an unknown declaration, live')
def step_authority_unknown(context, code):
    _send_response(context, "UNKNOWN0000000000000000000000000", code, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))


@step(r'"(?P<name>\w+)" is copied as "(?P<copy>\w+)"')
def step_copy(context, name, copy):
    r = _remember(context, _post("CUSTDECL", {"SHIPMENT_NBR": _shipment_nbr(), "CLONED_FROM_OID": _decl(context, name)}))
    assert r.status_code == 201, f"copy: {r.status_code} {r.text[:400]}"
    context.names[copy] = r.json()["data"]["id"]


@step(r'the timeout scan runs')
def step_timeout_scan(context):
    r = _remember(context, requests.post(f"{HOST}/declaration_timeout_scan"))
    assert r.status_code == 200, r.text[:400]


# ----- Then -----------------------------------------------------------------------------------------------------

@step(r'the request is accepted')
def step_accepted(context):
    assert context.response.status_code in (200, 201, 204), \
        f"expected success, got {context.response.status_code}: {context.response.text[:500]}"


@step(r'the request is rejected with "(?P<text>[^"]+)"')
def step_rejected(context, text):
    r = context.response
    assert r.status_code >= 400, f"expected a rejection, got {r.status_code}: {r.text[:300]}"
    assert text in r.text, f"expected '{text}' in: {r.text[:800]}"


@step(r'the rejection also says "(?P<text>[^"]+)"')
def step_rejection_also(context, text):
    assert text in context.response.text, f"expected '{text}' in: {context.response.text[:800]}"


@step(r'"(?P<name>\w+)" field (?P<column>[A-Z_]+) is "(?P<value>[^"]*)"')
def step_field_is(context, name, column, value):
    actual = _get("CUSTDECL", _decl(context, name))[column]
    if isinstance(actual, (int, float)) and not isinstance(actual, bool):
        assert float(actual) == float(value), f"{column}: expected {value}, got {actual}"
    else:
        actual_text = "" if actual is None else str(actual)
        if column == "RELEASE_DT":
            actual_text = actual_text[:10]
        if column in ("DECLARED_VALUE_AMT", "LINE_TOTAL_AMT"):
            assert float(actual_text or 0) == float(value), f"{column}: expected {value}, got {actual}"
        else:
            assert actual_text == value, f"{column}: expected '{value}', got '{actual}'"


@step(r'"(?P<name>\w+)" field (?P<column>[A-Z_]+) is set')
def step_field_set(context, name, column):
    assert _get("CUSTDECL", _decl(context, name))[column] not in (None, ""), f"{column} is not set"


@step(r'"(?P<name>\w+)" field (?P<column>[A-Z_]+) is empty')
def step_field_empty(context, name, column):
    assert _get("CUSTDECL", _decl(context, name))[column] in (None, ""), f"{column} is set"


@step(r'the first line of "(?P<name>\w+)" has value (?P<value>[\d.]+)')
def step_line_value(context, name, value):
    actual = _first_line(context, name)["attributes"]["LINE_VALUE_AMT"]
    assert float(actual or 0) == float(value), f"LINE_VALUE_AMT: expected {value}, got {actual}"


@step(r'"(?P<name>\w+)" has an activity "(?P<act>\w+)" from "(?P<old>[^"]*)" to "(?P<new>\w+)"')
def step_activity(context, name, act, old, new):
    rows = [each["attributes"] for each in _children("CUSTDECLACTIVITY", _decl(context, name))]
    match = [each for each in rows if each["ACT_TYPE_CD"] == act and (each["OLD_STATUS_CD"] or "-") == old
             and each["NEW_STATUS_CD"] == new]
    assert match, f"no activity {act} {old}->{new}; activities: {[(e['ACT_TYPE_CD'], e['OLD_STATUS_CD'], e['NEW_STATUS_CD']) for e in rows]}"


@step(r'"(?P<name>\w+)" has an activity "(?P<act>\w+)" described as "(?P<text>[^"]+)"')
def step_activity_desc(context, name, act, text):
    rows = [each["attributes"] for each in _children("CUSTDECLACTIVITY", _decl(context, name))]
    assert [each for each in rows if each["ACT_TYPE_CD"] == act and text in (each["ACT_DESC"] or "")], \
        f"no activity {act} with '{text}': {[(e['ACT_TYPE_CD'], e['ACT_DESC']) for e in rows]}"


@step(r'"(?P<name>\w+)" has (?P<count>\d+) authority responses')
def step_response_count(context, name, count):
    assert len(_children("AUTHRESPONSE", _decl(context, name))) == int(count)


@step(r'the response message was processed')
def step_response_processed(context):
    assert context.blob.get("is_processed") and not context.blob.get("error_text"), f"blob: {context.blob}"


@step(r'the response message has an error')
def step_response_error(context):
    assert context.blob.get("error_text") or not context.blob.get("is_processed"), f"blob: {context.blob}"


@step(r'the (?P<kind>declare|cancel) message for "(?P<name>\w+)" was published (?P<count>\d+) times?')
def step_published(context, kind, name, count):
    topic = {"declare": "declaration_declare", "cancel": "declaration_cancel"}[kind]
    time.sleep(0.3)
    actual = _publish_count(topic, _decl(context, name))
    assert actual == int(count), f"{topic} for {_decl(context, name)}: expected {count}, published {actual}"


@step(r'"(?P<copy>\w+)" is linked to "(?P<name>\w+)"')
def step_linked(context, copy, name):
    assert _get("CUSTDECL", _decl(context, copy))["CLONED_FROM_OID"] == _decl(context, name)


@step(r'the timeout is set back to (?P<hours>\d+) hours')
def step_timeout_restore(context, hours):
    _set_timeout_hours(int(hours))
    context.restore_timeout = False


use_step_matcher("parse")
