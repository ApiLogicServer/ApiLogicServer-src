"""
Feature: Order Flow Dashboard

  Scenario: Show that orders are flowing
    Given orders arrive through the B2B API and the Kafka topic order_b2b
    When an operator opens the Admin App home page
    Then maintain daily totals of orders (count and total amount), and of order_b2b messages and B2B requests
         (received, processed, rejected, and not yet done)
    And chart the daily totals for the last 30 days, showing a day with no activity as zero
    And date each Order, message and request when it arrives
    And show current data each time the page is opened

API service dashboard: the Admin App home page charts (/dashboard), read from the rule-maintained DailyFlow totals.
"""
import datetime
import logging
import safrs
from flask import jsonify
from jinja2 import Environment, FileSystemLoader
from database import models

app_logger = logging.getLogger("api_logic_server_app")

DAYS = 30   # the chart window


def _window(session) -> list:
    """Dashboard query: the last DAYS days of DailyFlow, oldest first, with a zero row for each day that has no bucket."""
    today = datetime.date.today()
    days = [(today - datetime.timedelta(days=n)).strftime('%Y-%m-%d') for n in range(DAYS - 1, -1, -1)]
    rows = {r.day: r for r in session.query(models.DailyFlow).filter(models.DailyFlow.day >= days[0]).all()}
    return [(day, rows.get(day)) for day in days]


def _v(row, column):
    """Dashboard value: a DailyFlow figure, 0 for a quiet day (no row) or a null."""
    value = getattr(row, column, None) if row is not None else None
    return float(value or 0)


def orders_query() -> dict:
    """Dashboard query: orders per day (count) for the last 30 days."""
    try:
        session = safrs.DB.session
        results = [{"Day": day[5:], "Orders": _v(row, "order_count")} for day, row in _window(session)]
        return {"results": results, "series": ["Orders"], "title": "Orders per day", "chart_type": "bar", "xAxis": "Day"}
    except Exception as e:
        app_logger.error(f"orders chart query failed: {e}")
        return {"error": "chart unavailable", "results": [], "series": []}


def order_amount_query() -> dict:
    """Dashboard query: order amount per day for the last 30 days."""
    try:
        session = safrs.DB.session
        results = [{"Day": day[5:], "Amount": _v(row, "order_amount")} for day, row in _window(session)]
        return {"results": results, "series": ["Amount"], "title": "Order amount per day", "chart_type": "bar", "xAxis": "Day"}
    except Exception as e:
        app_logger.error(f"order amount chart query failed: {e}")
        return {"error": "chart unavailable", "results": [], "series": []}


def _flow_query(prefix: str, title: str) -> dict:
    """Dashboard query: received / processed / rejected / pending per day, for messages or requests."""
    try:
        session = safrs.DB.session
        series = ["Processed", "Rejected", "Pending"]
        results = [{"Day": day[5:],
                    "Processed": _v(row, f"{prefix}_processed_count"),
                    "Rejected": _v(row, f"{prefix}_rejected_count"),
                    "Pending": _v(row, f"{prefix}_pending_count")} for day, row in _window(session)]
        return {"results": results, "series": series, "title": title, "chart_type": "bar", "xAxis": "Day", "stacked": True}
    except Exception as e:
        app_logger.error(f"{prefix} chart query failed: {e}")
        return {"error": "chart unavailable", "results": [], "series": []}


CHARTS = {
    "orders": orders_query,
    "order_amount": order_amount_query,
    "messages": lambda: _flow_query("message", "order_b2b messages per day (received = processed + rejected + pending)"),
    "requests": lambda: _flow_query("request", "B2B requests per day (received = processed + rejected + pending)"),
}


def add_service(app, api, project_dir, swagger_host: str, PORT: str, method_decorators=[]):
    """API service dashboard: registers /dashboard (the iframes) and /chart_graphics/<name> (each chart, rendered)."""

    @app.route('/dashboard', methods=['GET'])
    def dashboard():
        """Dashboard: two rows of charts; relative src, so it works on any host."""
        def frame(name):
            return (f'<iframe src="/chart_graphics/{name}" '
                    f'style="flex: 1; border: none; width: 48%; height: 200px;"></iframe>')
        row1 = f'<div style="display: flex; flex-direction: row; gap: 10px;">{frame("orders")}{frame("order_amount")}</div>'
        row2 = f'<div style="display: flex; flex-direction: row; gap: 10px;">{frame("messages")}{frame("requests")}</div>'
        return f'<div style="display: flex; flex-direction: column; gap: 10px;">{row1}{row2}</div>'

    @app.route('/chart_graphics/<path:path>', methods=['GET'])
    def chart_graphics(path):
        """Dashboard chart: rendered on every request (never cached), so the page shows current data."""
        if path not in CHARTS:
            return jsonify({"result": "not found"}), 404
        template = Environment(loader=FileSystemLoader('ui/templates')).get_template('multi_series_chart.jinja')
        return template.render(result=CHARTS[path]())
