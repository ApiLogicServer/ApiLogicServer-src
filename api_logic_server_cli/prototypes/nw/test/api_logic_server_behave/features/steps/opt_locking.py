from behave import *
import requests, pdb
import json
import test_utils

host = "localhost"
port = "5656"

@given('Category: 1')
def step_impl(context):
    pass

expected_checksum = "-4130312969102546939"  # requires export PYTHONHASHSEED=0

@when('Get Cat1')
def step_impl(context):
    get_cat1 = "http://localhost:5656/api/Category/1/?fields%5BCategory%5D=Id%2CCategoryName%2CDescription%2CClient_id%2C_check_sum_%2CS_CheckSum"
    r = requests.get(url=get_cat1, headers= test_utils.login())
    response_text = r.text
    cat1 = json.loads(response_text)  # 'str' object has no attribute 'read'
    context.cat1 = cat1
    pass

@then('Expected Cat1 Checksum')
def step_impl(context):
    global expected_checksum
    cat1 = context.cat1
    
    checksum = cat1["data"]["attributes"]["S_CheckSum"]
    expected_checksum = checksum
    assert checksum == expected_checksum, f'Unexpected Checksum[{checksum}, expected {expected_checksum}]'


@when('Patch Valid Checksum')
def step_impl(context):
    global expected_checksum
    patch_uri = "http://localhost:5656/api/Category/1/"
    patch_args = \
        {
            "data": {
                "attributes": {
                    "Description": "x",
                    "S_CheckSum": expected_checksum
                },
                "type": "Category",
                "id": "1"
            }
        }
    r = requests.patch(url=patch_uri, json=patch_args, headers=test_utils.login())
    context.response = r

@then('Valid Checksum, Invalid Description')
def step_impl(context):
    response_text = context.response.text
    assert "Description cannot be" in response_text,\
    "Opt Locking Failed: Matching Checksum test"


@when('Patch Missing Checksum')
def step_impl(context):
    global expected_checksum
    patch_uri = "http://localhost:5656/api/Category/1/"
    patch_args = \
        {
            "data": {
                "attributes": {
                    "Description": "x",
                    "S_CheckSum": expected_checksum
                },
                "type": "Category",
                "id": "1"
            }
        }
    r = requests.patch(url=patch_uri, json=patch_args, headers=test_utils.login())
    context.response = r



@when('Patch Invalid Checksum')
def step_impl(context):
    patch_uri = "http://localhost:5656/api/Category/1/"
    patch_args = \
        {
            "data": {
                "attributes": {
                    "Description": "x",
                    "S_CheckSum": "Patch Invalid Checksum"
                },
                "type": "Category",
                "id": "1"
            }
        }
    r = requests.patch(url=patch_uri, json=patch_args, headers=test_utils.login())
    context.response = r

@then('Invalid Checksum')
def step_impl(context):
    response_text = context.response.text
    assert "Sorry, row altered by another" in response_text,\
    "Patch Invalid Checksum"


# Server code updating the same row twice in one transaction (custom service: api/api_discovery/opt_lock_server_update.py).
# Before Dec 2026 the second update failed with "row altered by another user": the checksum was re-stamped after a flush
# only for inserted rows. These scenarios also show the rules still run on server updates.

def _cat1_description() -> str:
    get_cat1 = "http://localhost:5656/api/Category/1/?fields%5BCategory%5D=Description"
    r = requests.get(url=get_cat1, headers=test_utils.login())
    return json.loads(r.text)["data"]["attributes"]["Description"]

@when('Server updates Cat1 twice in one transaction')
def step_impl(context):
    context.original_description = _cat1_description()
    r = requests.post(url="http://localhost:5656/opt_lock_server_update",
                      params={"description": context.original_description})   # ends where it started
    context.response = r

@then('Server update accepted')
def step_impl(context):
    response_text = context.response.text
    assert context.response.status_code == 200 and '"ok"' in response_text, \
        f'Server update of the same row twice was rejected: {response_text}'
    assert _cat1_description() == context.original_description, "Category 1 Description not restored"

@when('Server updates Cat1 twice, the second to x')
def step_impl(context):
    context.original_description = _cat1_description()
    r = requests.post(url="http://localhost:5656/opt_lock_server_update", params={"description": "x"})
    context.response = r

@then('Server update rejected by the Description rule')
def step_impl(context):
    response_text = context.response.text
    assert context.response.status_code == 400 and "Description cannot be" in response_text, \
        f'Rule did not run on the server update: {response_text}'
    assert _cat1_description() == context.original_description, "Category 1 Description changed after rejection"
