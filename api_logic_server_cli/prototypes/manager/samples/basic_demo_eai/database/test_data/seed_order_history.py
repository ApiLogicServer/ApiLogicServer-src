#!/usr/bin/env python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))  # project root on the path
import os, logging, logging.config, sys
from config import server_setup
import api.system.api_utils as api_utils
from flask import Flask
import logging
import config.config as config

os.environ["PROJECT_DIR"] = os.environ.get("PROJECT_DIR", os.path.abspath(os.path.dirname(__file__)))

app_logger = server_setup.logging_setup()
app_logger.setLevel(logging.INFO) 

current_path = os.path.abspath(os.path.dirname(__file__))
sys.path.extend([current_path, '.'])

flask_app = Flask("API Logic Server", template_folder='ui/templates')
flask_app.config.from_object(config.Config)
flask_app.config.from_prefixed_env(prefix="APILOGICPROJECT")

args = server_setup.get_args(flask_app)

server_setup.api_logic_server_setup(flask_app, args)

from database.models import *
import safrs
import safrs
os.environ["OPT_LOCKING"] = "ignored"   # this script's own run only: it sends no client checksum

# Order history for the Order Flow Dashboard (demo_eai §6): the 30 days before today, inserted through the ORM with
# the rules active, so the daily totals are derived (insert_parent creates each day's row), never written by SQL.
#   - weekdays 4-7 orders, weekends 1-2; about half arrive as B2B requests, half as order_b2b messages
#   - one day (10 days ago) with mostly rejected messages; no activity 3 and 2 days ago
#   - every seeded order is shipped the day it arrives, so customer balances (unshipped orders) are unchanged
# Run once from the project root, with the server stopped:
#     PROJECT_DIR=$(pwd) python database/test_data/seed_order_history.py
import datetime, json, random

random.seed(20261220)
PRODUCTS = {1: "Gadget", 2: "Widget", 4: "Doodad", 5: "Green"}
CUSTOMERS = {1: "Alice", 2: "Bob", 3: "Charlie", 5: "Silent"}

with flask_app.app_context():
    session = safrs.DB.session
    today = datetime.date.today()
    totals = {"orders": 0, "requests": 0, "messages": 0, "rejected": 0}
    for days_ago in range(30, 0, -1):
        day = today - datetime.timedelta(days=days_ago)
        if days_ago in (3, 2):
            continue                                            # no activity: the chart shows zero
        weekend = day.weekday() >= 5
        n_orders = random.randint(1, 2) if weekend else random.randint(4, 7)
        for n in range(n_orders):
            arrived = datetime.datetime.combine(day, datetime.time(8 + n, random.randint(0, 59)))
            customer_id = random.choice(list(CUSTOMERS))
            items = [(pid, random.randint(1, 3)) for pid in random.sample(list(PRODUCTS), random.randint(1, 2))]
            payload = {"Account": CUSTOMERS[customer_id], "Notes": f"history {day}",
                       "Items": [{"Name": PRODUCTS[p], "QuantityOrdered": q} for p, q in items]}
            order = Order(customer_id=customer_id, notes=payload["Notes"], CreatedOn=day, date_shipped=day)
            for pid, qty in items:
                order.ItemList.append(Item(product_id=pid, quantity=qty))
            session.add(order)
            if n % 2 == 0:
                session.add(OrderB2bRequest(payload=json.dumps(payload), is_processed=True, CreatedOn=arrived))
                totals["requests"] += 1
            else:
                session.add(OrderB2bMessage(payload=json.dumps(payload), is_processed=True, CreatedOn=arrived))
                totals["messages"] += 1
            totals["orders"] += 1
        if days_ago == 10:                                      # a bad partner feed: mostly rejected messages
            for n in range(5):
                arrived = datetime.datetime.combine(day, datetime.time(15, n * 10))
                session.add(OrderB2bMessage(payload=json.dumps({"Account": "Unknown Partner", "Items": []}),
                                            is_processed=False, error_text="Customer not found: Unknown Partner",
                                            CreatedOn=arrived))
                totals["messages"] += 1
                totals["rejected"] += 1
        session.commit()
    print(f"seeded: {totals}")
