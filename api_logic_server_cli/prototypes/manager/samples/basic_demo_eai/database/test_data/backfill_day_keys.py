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

# One-time backfill (queries_dashboards.md, 4b): the orders that existed before the Order Flow Dashboard have a
# CreatedOn but no day key, so no DailyFlow bucket counts them. Setting CreatedOnDay through the ORM, with the rules
# active, lets insert_parent create and adjust the day rows.  Run from the project root, with the server stopped:
#     PROJECT_DIR=$(pwd) python database/test_data/backfill_day_keys.py
with flask_app.app_context():
    session = safrs.DB.session
    for order in session.query(Order).filter(Order.CreatedOnDay.is_(None)).all():
        if order.CreatedOn is not None:
            order.CreatedOnDay = order.CreatedOn.strftime('%Y-%m-%d')
    session.commit()
    print("Backfilled:", [(o.id, o.CreatedOnDay) for o in session.query(Order).all()])
