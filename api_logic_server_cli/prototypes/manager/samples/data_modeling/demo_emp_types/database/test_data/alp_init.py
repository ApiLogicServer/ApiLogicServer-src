#!/usr/bin/env python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))  # ensure project root on path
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
from datetime import date
import os
os.environ['AGGREGATE_DEFAULTS'] = 'True'

with flask_app.app_context():
    safrs.DB.create_all()
    session = safrs.DB.session
    eng = Department(name="Engineering", budget=20000)
    sales = Department(name="Sales", budget=15000)
    local = LaborUnion(name="Local 42", dues_rate=1.5)
    session.add_all([eng, sales, local]); session.commit()
    session.add_all([
        Employee(name="Sally Salaried", type="salaried", dept_id=eng.id, salary=6000, military="no"),
        Employee(name="Hank Hourly", type="hourly", dept_id=eng.id, hours_worked=40, hourly_rate=50, union_id=local.id, military="yes", branch="Navy", rank="Petty Officer", service_years=4),
        Employee(name="Holly Hourly", type="hourly", dept_id=eng.id, hours_worked=30, hourly_rate=40, military="no"),
        Employee(name="Carl Commissioned", type="commissioned", dept_id=sales.id, base_salary=3000, military="yes", branch="Army", rank="Sergeant", service_years=6),
    ]); session.commit()
    carl = session.query(Employee).filter_by(name="Carl Commissioned").one()
    session.add_all([Order(employee_id=carl.id, customer_name="Acme", amount=1200), Order(employee_id=carl.id, customer_name="Globex", amount=800)])
    session.commit()
    print("seeded")
