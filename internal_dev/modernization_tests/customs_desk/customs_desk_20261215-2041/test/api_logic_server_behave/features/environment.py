"""
Behave hooks, shared by every project.

* times each scenario -> logs/scenario_times.json (seconds), which the Requirements Traceability Report shows
  next to each scenario (the whole run's time is written into behave.log by behave_run.py)
* forgets the previous run's records, so the report reads only this run:
    logs/scenario_times.json
    logs/delivery_modes.json   (how Kafka messages were delivered, 'live' or 'simulated': written by the steps of
                                projects with a Kafka subscribe pipeline; see docs/training/testing.md, Step 1d)
"""
import json
import time
from pathlib import Path
import urllib3.util.connection

# The server listens on IPv4 only. On Windows, 'localhost' resolves to IPv6 (::1) first, and each request
# waits ~2 s before falling back to IPv4 (measured: 2042 ms vs 2 ms per request). Resolve IPv4 only.
urllib3.util.connection.HAS_IPV6 = False

LOGS = Path(__file__).resolve().parent.parent / 'logs'
TIMES_FILE = LOGS / 'scenario_times.json'
RECORD_FILES = (TIMES_FILE, LOGS / 'delivery_modes.json')

_times = {}


def before_all(context):
    _times.clear()
    for each in RECORD_FILES:
        if each.is_file():
            each.unlink()


def before_scenario(context, scenario):
    context.scenario_started = time.perf_counter()


def after_scenario(context, scenario):
    if getattr(context, 'restore_timeout', False):   # customs_desk: a failed timeout scenario puts timeout_hours back
        import requests
        requests.patch('http://localhost:5656/api/SysConfig/1/', headers={'Content-Type': 'application/vnd.api+json'},
                       json={'data': {'type': 'SysConfig', 'id': '1', 'attributes': {'timeout_hours': 4}}})
        context.restore_timeout = False
    started = getattr(context, 'scenario_started', None)
    if started is None:
        return
    _times[f'{scenario.feature.name} / {scenario.name}'] = round(time.perf_counter() - started, 3)
    LOGS.mkdir(parents=True, exist_ok=True)
    TIMES_FILE.write_text(json.dumps(_times, indent=2), encoding='utf-8')
