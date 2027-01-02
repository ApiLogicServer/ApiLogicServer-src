"""
Steps for the emp_types requirements: Department Budget, Employee Pay, Military Compensation.
Each scenario creates its own timestamped Departments, Unions, Employees and Orders through the API.
"""
from behave import *
import requests, time
from decimal import Decimal
import test_utils

API = 'http://localhost:5656/api'
_seq = [0]


def _unique(prefix: str) -> str:
    _seq[0] += 1
    return f"{prefix} {time.time_ns()}-{_seq[0]}"


def _value(context, text: str):
    if text == 'union':
        return context.union_id
    if text == 'none':
        return None
    try:
        return int(text)
    except ValueError:
        try:
            return float(text)
        except ValueError:
            return text


def _attrs(context, spec: str) -> dict:
    result = {}
    for pair in spec.split(','):
        key, value = pair.split('=', 1)
        result[key.strip()] = _value(context, value.strip())
    return result


def _post(context, resource: str, attributes: dict):
    body = {"data": {"type": resource, "attributes": attributes}}
    context.response = requests.post(f"{API}/{resource}/", json=body, headers=context.header)
    return context.response


def _patch(context, resource: str, row_id: int, attributes: dict):
    body = {"data": {"type": resource, "id": str(row_id), "attributes": attributes}}
    context.response = requests.patch(f"{API}/{resource}/{row_id}/", json=body, headers=context.header)
    return context.response


def _get(context, resource: str, row_id: int) -> dict:
    r = requests.get(f"{API}/{resource}/{row_id}/", headers=context.header)
    assert r.status_code == 200, f"GET {resource} {row_id}: {r.status_code} {r.text}"
    return r.json()["data"]["attributes"]


def _same(actual, expected: str) -> bool:
    try:
        return Decimal(str(actual or 0)) == Decimal(expected)
    except Exception:
        return str(actual) == expected


@given('logged in as {user}')
def step_impl(context, user):
    test_utils.prt(f"\n\n{context.scenario.name}\n", context.scenario.name)
    context.header = test_utils.login(user)
    context.depts, context.emps, context.orders = [], [], []


@step('a Department with budget {budget:d}')
def step_impl(context, budget):
    r = _post(context, "Department", {"name": _unique("Dept"), "budget": budget})
    assert r.status_code == 201, f"Department: {r.status_code} {r.text}"
    context.depts.append(int(r.json()["data"]["id"]))


@step('a Union with dues rate {rate}')
def step_impl(context, rate):
    r = _post(context, "LaborUnion", {"name": _unique("Union"), "dues_rate": float(rate)})
    assert r.status_code == 201, f"LaborUnion: {r.status_code} {r.text}"
    context.union_id = int(r.json()["data"]["id"])


@step('a {emp_type} Employee is added with {spec}')
def step_impl(context, emp_type, spec):
    attributes = {"name": _unique("Emp"), "dept_id": context.depts[-1], "Type": emp_type}
    attributes.update(_attrs(context, spec))
    r = _post(context, "Employee", attributes)
    if r.status_code == 201:
        context.emps.append(int(r.json()["data"]["id"]))


@step('the Employee is changed with {spec}')
def step_impl(context, spec):
    _patch(context, "Employee", context.emps[-1], _attrs(context, spec))


@when('the Employee is moved to the second Department')
def step_impl(context):
    r = _patch(context, "Employee", context.emps[-1], {"dept_id": context.depts[1]})
    assert r.status_code == 200, f"move: {r.status_code} {r.text}"


@when('the Union dues rate is changed to {rate}')
def step_impl(context, rate):
    r = _patch(context, "LaborUnion", context.union_id, {"dues_rate": float(rate)})
    assert r.status_code == 200, f"Union change: {r.status_code} {r.text}"


@when('the first Employee is deleted')
def step_impl(context):
    r = requests.delete(f"{API}/Employee/{context.emps[0]}/", headers=context.header)
    assert r.status_code in (200, 204), f"delete: {r.status_code} {r.text}"


@step('an Order of {amount:d} is added for the Employee')
def step_impl(context, amount):
    r = _post(context, "Order", {"employee_id": context.emps[-1], "customer_name": _unique("Customer"), "amount": amount})
    if r.status_code == 201:
        context.orders.append(int(r.json()["data"]["id"]))


@when('the Order amount is changed to {amount:d}')
def step_impl(context, amount):
    r = _patch(context, "Order", context.orders[-1], {"amount": amount})
    assert r.status_code == 200, f"Order change: {r.status_code} {r.text}"


@when('the Order is moved to the second Employee')
def step_impl(context):
    r = _patch(context, "Order", context.orders[-1], {"employee_id": context.emps[1]})
    assert r.status_code == 200, f"Order move: {r.status_code} {r.text}"


@when('the Order is deleted')
def step_impl(context):
    r = requests.delete(f"{API}/Order/{context.orders[-1]}/", headers=context.header)
    assert r.status_code in (200, 204), f"Order delete: {r.status_code} {r.text}"


@then('it is accepted')
def step_impl(context):
    assert context.response.status_code in (200, 201), f"expected success: {context.response.status_code} {context.response.text}"


@then('it is rejected with "{message}"')
def step_impl(context, message):
    r = context.response
    assert r.status_code >= 400, f"expected a rejection, got {r.status_code}"
    assert message in r.text, f"expected '{message}' in: {r.text}"


@then('the Department total salary is {expected}')
def step_impl(context, expected):
    actual = _get(context, "Department", context.depts[-1])["total_salary"]
    assert _same(actual, expected), f"total_salary {actual}, expected {expected}"


@then('Department {n:d} total salary is {expected}')
def step_impl(context, n, expected):
    actual = _get(context, "Department", context.depts[n - 1])["total_salary"]
    assert _same(actual, expected), f"Department {n} total_salary {actual}, expected {expected}"


@then('the Employee {column} is {expected}')
def step_impl(context, column, expected):
    actual = _get(context, "Employee", context.emps[-1])[column]
    assert _same(actual, expected), f"{column} {actual}, expected {expected}"


@then('Employee {n:d} {column} is {expected}')
def step_impl(context, n, column, expected):
    actual = _get(context, "Employee", context.emps[n - 1])[column]
    assert _same(actual, expected), f"Employee {n} {column} {actual}, expected {expected}"
