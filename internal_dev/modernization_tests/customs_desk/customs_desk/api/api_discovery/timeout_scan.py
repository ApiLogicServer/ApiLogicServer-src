"""
Feature: Copy and Timeout

**R21. Timeout.** A declaration in SUBM with no response from the authority 4 hours after its submit time moves to TMOT.
The scheduler checks every 15 minutes.

API service timeout scan: the scheduler (every 15 minutes, a background timer started with the server) and an endpoint to
run it now (POST /timeout_scan). Each declaration still in SUBM whose submit time is older than SysConfig.timeout_hours
gets the action 'timeout' (Rule.state changes it to TMOT, and the activity is recorded). Any response moves a declaration
out of SUBM, so "still SUBM" is "no response since it was submitted".

    curl -X POST http://localhost:5656/timeout_scan

APILOGICPROJECT_TIMEOUT_SCAN = false (environment or config/default.env) turns the timer off; the endpoint stays.
"""
import datetime
import logging
import os
import threading
import safrs
from flask import jsonify
from database import models

app_logger = logging.getLogger(__name__)
SCAN_MINUTES = 15   # the legacy container timer (requirements.md R21; the timer is infrastructure, section 10)


def run_timeout_scan(session) -> list:
    """API service timeout scan: requests the 'timeout' action on every SUBM declaration past SysConfig.timeout_hours; returns their keys."""
    hours = models.SysConfig.current(session).timeout_hours or 4
    cutoff = datetime.datetime.now() - datetime.timedelta(hours=hours)
    due = session.query(models.CUSTDECL).filter(models.CUSTDECL.STATUS_CD == 'SUBM', models.CUSTDECL.SUBMIT_TMSTP <= cutoff).all()
    for decl in due:
        decl.status_action = "timeout"
    session.commit()
    return [decl.DECL_OID for decl in due]


def add_service(app, api, project_dir, swagger_host: str, PORT: str, method_decorators=[]):
    """API service timeout scan: registers POST /timeout_scan and starts the 15-minute timer."""

    @app.route('/timeout_scan', methods=['POST'])
    def timeout_scan():
        """API service timeout scan: run the timeout scan now; returns the declarations timed out."""
        timed_out = run_timeout_scan(safrs.DB.session)
        return jsonify({"timed_out": timed_out, "count": len(timed_out)})

    def _tick():
        """API service timeout scan: the scheduler tick, every SCAN_MINUTES, in the app context."""
        with app.app_context():
            try:
                timed_out = run_timeout_scan(safrs.DB.session)
                if timed_out:
                    app_logger.info(f"timeout scan: {len(timed_out)} declaration(s) timed out: {timed_out}")
            except Exception:
                safrs.DB.session.rollback()
                app_logger.exception("timeout scan failed")
        _schedule()

    def _schedule():
        """API service timeout scan: arms the next tick (a daemon timer, so it never holds the server open)."""
        timer = threading.Timer(SCAN_MINUTES * 60, _tick)
        timer.daemon = True
        timer.start()

    if os.getenv("APILOGICPROJECT_TIMEOUT_SCAN", "true").lower() != "false":
        _schedule()
        app_logger.info(f"timeout scan: every {SCAN_MINUTES} minutes (POST /timeout_scan to run it now)")
