#!/usr/bin/env python
import os, logging, logging.config, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))   # the project root, so config, api and database import
os.environ.setdefault("OPT_LOCKING", "ignored")   # a seed is our own code, not a user's edit: a row the seed changes twice (an action after its insert) would fail the optimistic-locking check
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
from database import models   # the guidance's snippets use models.X
import safrs
from datetime import date
import os
os.environ['AGGREGATE_DEFAULTS'] = 'True'

with flask_app.app_context():
    safrs.DB.create_all()
    # try:
    #     alice = Customer(id=1, name="Alice", credit_limit=1000, balance=0, total_orders=0)
    #     safrs.DB.session.add(alice)
    #     safrs.DB.session.commit()
    # except Exception as e:
    #     print(f"Error adding variable to session: {e}")

    
