"""
Feature: Copy and Timeout

**R21. Timeout.** A declaration in SUBM with no response from the authority 4 hours after its submit time moves to TMOT.
The scheduler checks every 15 minutes.

API service declaration timeout scan: the write path of R21 (no rule fires on a response that never arrives). The
scheduler (cron, or the container's timer; its infrastructure is out of scope) calls it every 15 minutes:

    curl -X POST http://localhost:5656/declaration_timeout_scan

For each declaration in SUBM whose submit time is SysConfig.timeout_hours old, it requests the action 'timeout'.
Rule.state does the rest: the transition SUBM --timeout [overdue]--> TMOT, and its activity row (R10).
"""
import datetime
import logging
import safrs
from flask import jsonify
from database import models

app_logger = logging.getLogger(__name__)


def process_timeouts(session) -> list:
    """API service declaration timeout scan: requests the timeout action for every SUBM declaration past its
    timeout_hours (SysConfig); returns the shipment numbers moved to TMOT."""
    hours = models.SysConfig.current(session).timeout_hours
    due_before = datetime.datetime.now() - datetime.timedelta(hours=hours)
    due = session.query(models.CUSTDECL).filter(models.CUSTDECL.STATUS_CD == 'SUBM',
                                                models.CUSTDECL.SUBMIT_TMSTP <= due_before).all()
    for each in due:
        each.status_action = 'timeout'
    session.commit()
    return [each.SHIPMENT_NBR for each in due]


def add_service(app, api, project_dir, swagger_host: str, PORT: str, method_decorators=[]):
    """API service declaration timeout scan: registers POST /declaration_timeout_scan."""

    @app.route('/declaration_timeout_scan', methods=['POST'])
    def declaration_timeout_scan():
        """API service declaration timeout scan: moves overdue SUBM declarations to TMOT (R21)."""
        session = safrs.DB.session
        try:
            moved = process_timeouts(session)
        except Exception as e:
            session.rollback()
            app_logger.exception("declaration_timeout_scan failed")
            return jsonify({"error": str(e)}), 400
        return jsonify({"timed_out": moved, "count": len(moved)})
