"""
Seed data for Order to Cash: Orders waiting in each queue, and one approval past its deadline.

Run against the RUNNING server (the rules and security run, as each user would act):
    python database/test_data/seed_order_to_cash.py
It creates, as the people in the process (password p):
    Order for Alice, 10 Gadgets (1,500)  - submitted by sam: in the sales managers' approval queue (Queued)
    Order for Bob, 8 Gadgets (1,200)     - submitted by sam, claimed by joe (joe's work)
    Order for Alice, 12 Widgets (1,080)  - submitted by sam, Queued, its Respond By back-dated to yesterday: past its deadline
                                           (the timer escalates it to the sales director within a minute or so)
    Order for Charlie, 2 Gadgets (300)   - submitted by sam: under the threshold, in the warehouse queue (Queued)
    Order for Silent, 1 Doodad (110)     - submitted by sam, claimed by wes (wes's work)
    Order for Diana, 1 Widget (90)       - Started: sam is still editing it
The back-dating is a direct UPDATE (no rules), the same thing the timer debug service does: as if time had passed.
"""
import sqlite3
from pathlib import Path
import requests

B = "http://localhost:5656"
DB = Path(__file__).parent.parent / "db.sqlite"
_tokens = {}


def headers(user):
    if user not in _tokens:
        r = requests.post(f"{B}/api/auth/login", json={"username": user, "password": "p"})
        r.raise_for_status()
        _tokens[user] = r.json()["access_token"]
    return {"Authorization": f"Bearer {_tokens[user]}", "Content-Type": "application/vnd.api+json"}


def post(user, typ, attributes):
    r = requests.post(f"{B}/api/{typ}/", headers=headers(user), json={"data": {"type": typ, "attributes": attributes}})
    assert r.status_code == 201, r.text
    return int(r.json()["data"]["id"])


def action(user, typ, key, name):
    r = requests.post(f"{B}/api/{typ}/{key}/{name}", headers=headers(user), json={})
    assert r.status_code == 200, r.text


def task_of(typ_list, order_id):
    r = requests.get(f"{B}/api/Order/{order_id}/{typ_list}", headers=headers("sam"))
    return int(r.json()["data"][0]["id"])


def order(customer_id, product_id, quantity, notes, submit=True):
    order_id = post("sam", "Order", {"customer_id": customer_id, "notes": notes})
    post("sam", "Item", {"order_id": order_id, "product_id": product_id, "quantity": quantity})
    if submit:
        action("sam", "Order", order_id, "submit")
    return order_id


if __name__ == "__main__":
    a = order(1, 1, 10, "Alice: 10 Gadgets - awaiting approval")
    b = order(2, 1, 8, "Bob: 8 Gadgets - awaiting approval, claimed by joe")
    action("joe", "SysTaskOrderApproval", task_of("SysTaskOrderApprovalList", b), "claim")
    c = order(1, 2, 12, "Alice: 12 Widgets - approval past its deadline")
    late = task_of("SysTaskOrderApprovalList", c)
    d = order(3, 1, 2, "Charlie: 2 Gadgets - ready to ship")
    e = order(5, 4, 1, "Silent: 1 Doodad - ready to ship, claimed by wes")
    action("wes", "SysTaskOrderFulfillment", task_of("SysTaskOrderFulfillmentList", e), "claim")
    f = order(4, 2, 1, "Diana: 1 Widget - still being edited", submit=False)
    with sqlite3.connect(DB) as con:
        con.execute("UPDATE sys_task_order_approval SET respond_by = datetime('now', 'localtime', '-1 day') WHERE id = ?", (late,))
    print(f"Orders {a}, {b}, {c} awaiting approval (task {late} past its deadline); {d}, {e} ready to ship; {f} Started")
