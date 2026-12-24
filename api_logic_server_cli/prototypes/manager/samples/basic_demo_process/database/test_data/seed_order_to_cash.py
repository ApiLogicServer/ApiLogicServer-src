"""
Seed data for Order to Cash: Orders waiting in each queue, and one approval past its deadline.

Two steps, from the project root:
    python database/test_data/seed_order_to_cash.py              # 1. with the server RUNNING: places the Orders
    # stop the server, then:
    python database/test_data/seed_order_to_cash.py --past-due   # 2. with the server STOPPED: back-dates one approval
Step 1 goes through the API, logged in as each person (password p), so the rules and security run. Step 2 is a direct
UPDATE, as if 2 days had passed. Run it with the server stopped: a running server's timer would escalate that approval
at once, during seeding. Copy the result to database/db_seeded.sqlite: on the next start, the timer finds the approval
and escalates it to the sales director (pat), as the walkthrough shows.
It creates, as the people in the process (password p):
    Order for Alice, 10 Gadgets (1,500)  - submitted by sam: in the sales managers' approval queue (Queued)
    Order for Bob, 8 Gadgets (1,200)     - submitted by sam, claimed by joe (joe's work)
    Order for Alice, 12 Widgets (1,080)  - submitted by sam, Queued; step 2 back-dates its Respond By to yesterday
                                           (on the next start, the timer escalates it to the sales director)
    Order for Charlie, 2 Gadgets (300)   - submitted by sam: under the threshold, in the warehouse queue (Queued)
    Order for Silent, 1 Doodad (110)     - submitted by sam, claimed by wes (wes's work)
    Order for Diana, 1 Widget (90)       - Started: sam is still editing it
The back-dating is a direct UPDATE (no rules), the same thing the timer debug service does: as if time had passed.
"""
import sqlite3
import sys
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


LATE_NOTES = "Alice: 12 Widgets - approval past its deadline"


def past_due():
    """ step 2, server stopped: back-date the Respond By of LATE_NOTES's approval task (a direct UPDATE, no rules) """
    with sqlite3.connect(DB) as con:
        late = con.execute('SELECT t.id FROM sys_task_order_approval t JOIN "order" o ON o.id = t.order_id '
                           "WHERE o.notes = ? AND t.task_status = 'Queued'", (LATE_NOTES,)).fetchone()
        assert late, f"no Queued approval task for the Order '{LATE_NOTES}': run step 1 first"
        con.execute("UPDATE sys_task_order_approval SET respond_by = datetime('now', 'localtime', '-1 day') WHERE id = ?", late)
    print(f"Approval task {late[0]} is past its deadline: on the next start, the timer escalates it to the sales director")


def seed():
    """ step 1, server running: the Orders, placed and worked as each person would """
    a = order(1, 1, 10, "Alice: 10 Gadgets - awaiting approval")
    b = order(2, 1, 8, "Bob: 8 Gadgets - awaiting approval, claimed by joe")
    action("joe", "SysTaskOrderApproval", task_of("SysTaskOrderApprovalList", b), "claim")
    c = order(1, 2, 12, LATE_NOTES)
    late = task_of("SysTaskOrderApprovalList", c)
    d = order(3, 1, 2, "Charlie: 2 Gadgets - ready to ship")
    e = order(5, 4, 1, "Silent: 1 Doodad - ready to ship, claimed by wes")
    action("wes", "SysTaskOrderFulfillment", task_of("SysTaskOrderFulfillmentList", e), "claim")
    f = order(4, 2, 1, "Diana: 1 Widget - still being edited", submit=False)
    print(f"Orders {a}, {b}, {c} awaiting approval; {d}, {e} ready to ship; {f} Started")
    print(f"Next: stop the server, then: python database/test_data/seed_order_to_cash.py --past-due  (task {late})")


if __name__ == "__main__":
    past_due() if "--past-due" in sys.argv[1:] else seed()
