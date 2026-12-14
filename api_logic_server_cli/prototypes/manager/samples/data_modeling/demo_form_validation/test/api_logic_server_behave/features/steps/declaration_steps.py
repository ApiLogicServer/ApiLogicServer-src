"""
Steps for the Declaration features: Save the Form, Totals, Submit, Audit, Copy a Declaration.

Every scenario creates its own declaration, so runs are repeatable. No security in this sample.
Steps use @step (not given/when/then) so any step can follow any keyword.
"""
import requests
from behave import step
import test_utils

API = "http://localhost:5656/api"
HEADERS = {"Content-Type": "application/vnd.api+json"}


def post(context, resource: str, attributes: dict):
    context.response = requests.post(f"{API}/{resource}/", headers=HEADERS,
                                     json={"data": {"type": resource, "attributes": attributes}})
    return context.response


def patch(context, resource: str, id: int, attributes: dict):
    context.response = requests.patch(f"{API}/{resource}/{id}/", headers=HEADERS,
                                      json={"data": {"type": resource, "id": str(id), "attributes": attributes}})
    return context.response


def get(resource: str, id: int) -> dict:
    r = requests.get(f"{API}/{resource}/{id}/", headers=HEADERS)
    assert r.status_code == 200, f"GET {resource}/{id} failed: {r.text[:200]}"
    return r.json()["data"]["attributes"]


def children(resource: str, fk: str, id: int) -> list:
    r = requests.get(f"{API}/{resource}/?filter[{fk}]={id}&page[limit]=100", headers=HEADERS)
    assert r.status_code == 200, r.text[:200]
    return r.json()["data"]


def created_id(response) -> int:
    assert response.status_code < 300, f"insert failed: {response.status_code} {response.text[:300]}"
    return int(response.json()["data"]["id"])


def start(context):
    """ once per scenario: opens the scenario's logic log """
    if getattr(context, "started_for", None) != context.scenario.name:
        context.started_for = context.scenario.name
        context.lines = []
        test_utils.prt(f"\n\n{context.scenario.name} - starting\n", context.scenario.name)


def close(actual, expected) -> bool:
    return abs(float(actual or 0) - float(expected)) < 0.005


# ---------- setup ----------

@step('a new declaration at "{location}" with remarks "{remarks}" and declared value {value:d}')
def step_new_declaration(context, location, remarks, value):
    start(context)
    context.declaration_id = created_id(post(context, "Declaration",
                                             {"entry_location": location, "remarks": remarks, "declared_value": value}))


@step('a new empty declaration')
def step_new_empty(context):
    start(context)
    context.declaration_id = created_id(post(context, "Declaration", {}))


@step('the declaration has a line of {quantity:d} at {price:d}')
def step_line(context, quantity, price):
    context.lines.append(created_id(post(context, "DeclarationLine", {
        "declaration_id": context.declaration_id, "description": "part", "quantity": quantity, "unit_price": price})))


@step('the declaration has a Vendor party "{name}" in "{city}", "{country}"')
def step_vendor(context, name, city, country):
    created_id(post(context, "Party", {"declaration_id": context.declaration_id, "role": "Vendor",
                                       "name": name, "city": city, "country": country}))


# ---------- actions ----------

@step('the form is saved with entry location "{location}", remarks "{remarks}" and declared value {value:d}')
def step_save_form(context, location, remarks, value):
    patch(context, "Declaration", context.declaration_id,
          {"entry_location": location, "remarks": remarks, "declared_value": value})


@step('the form is saved with a blank entry location and remarks, and declared value 0')
def step_save_blanks(context):
    patch(context, "Declaration", context.declaration_id, {"entry_location": "", "remarks": "", "declared_value": 0})


@step('the declaration is submitted')
def step_submit(context):
    patch(context, "Declaration", context.declaration_id, {"status": "Submitted"})


@step("the first line's quantity is changed to {quantity:d}")
def step_change_quantity(context, quantity):
    patch(context, "DeclarationLine", context.lines[0], {"quantity": quantity})
    assert context.response.status_code < 300, context.response.text[:300]


@step('the second line is deleted')
def step_delete_line(context):
    context.response = requests.delete(f"{API}/DeclarationLine/{context.lines[1]}/", headers=HEADERS)
    assert context.response.status_code < 300, context.response.text[:300]


@step('an Importer party "{name}" in "{city}", "{country}" with email "{email}" is added')
def step_importer_email(context, name, city, country, email):
    post(context, "Party", {"declaration_id": context.declaration_id, "role": "Importer",
                            "name": name, "city": city, "country": country, "email": email})


@step('an Importer party "{name}" in "{city}", "{country}" with no contact is added')
def step_importer_no_contact(context, name, city, country):
    post(context, "Party", {"declaration_id": context.declaration_id, "role": "Importer",
                            "name": name, "city": city, "country": country})


@step('a declaration is created as a copy of it')
def step_copy(context):
    context.copy_id = created_id(post(context, "Declaration", {"copied_from_id": context.declaration_id}))


# ---------- checks ----------

@step('the request succeeds')
def step_succeeds(context):
    r = context.response
    assert r.status_code < 300, f"expected success, got {r.status_code}: {r.text[:300]}"


@step('the request is rejected with "{message}"')
def step_rejected(context, message):
    r = context.response
    assert 400 <= r.status_code < 500, f"expected a 4xx rejection, got {r.status_code}: {r.text[:200]}"
    assert message in r.text, f"expected '{message}' in: {r.text[:300]}"


@step('the rejection also says "{message}"')
def step_rejected_also(context, message):
    assert message in context.response.text, f"expected '{message}' in: {context.response.text[:300]}"


@step('the declaration {column} is "{value}"')
def step_declaration_text(context, column, value):
    assert get("Declaration", context.declaration_id)[column] == value, get("Declaration", context.declaration_id)


@step('the declaration {column} is {value:d}')
def step_declaration_number(context, column, value):
    actual = get("Declaration", context.declaration_id)[column]
    assert close(actual, value), f"{column}: expected {value}, got {actual}"


@step('the declaration has {count:d} audit row')
@step('the declaration has {count:d} audit rows')
def step_audit_count(context, count):
    rows = children("DeclarationAudit", "declaration_id", context.declaration_id)
    assert len(rows) == count, f"expected {count} audit rows, got {len(rows)}"


@step('the last audit row has old_declared_value {old:d} and declared_value {new:d}')
def step_audit_values(context, old, new):
    last = children("DeclarationAudit", "declaration_id", context.declaration_id)[-1]["attributes"]
    assert close(last["old_declared_value"], old) and close(last["declared_value"], new), last


@step('the copy {column} is "{value}"')
def step_copy_text(context, column, value):
    assert get("Declaration", context.copy_id)[column] == value, get("Declaration", context.copy_id)


@step('the copy {column} is {value:d}')
def step_copy_number(context, column, value):
    actual = get("Declaration", context.copy_id)[column]
    assert close(actual, value), f"{column}: expected {value}, got {actual}"


@step('the copy has {count:d} party')
def step_copy_parties(context, count):
    assert len(children("Party", "declaration_id", context.copy_id)) == count
