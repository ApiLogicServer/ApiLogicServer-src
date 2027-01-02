"""
Work queues: a dashboard of the project's task tables, on the Admin App's landing page (ui/admin/home.js frames it).

A process project has task tables (sys_task_<name>: one row per piece of work for a role, built from the Task pattern,
docs/context/tasks_and_timers.md). This page finds them in the database, and for each shows:

    - Open work by state: tasks not yet decided, counted by task_status, and how many are claimed
    - Overdue: open tasks past their respond_by (and how many were escalated), when the table has respond_by
    - Decided in the last 7 days, by task_status, when the table has decided_on

Nothing to write per project: the columns are the Task pattern's, and a view is left out when its columns are not there.
A project with no task tables gets an empty page, so the landing page shows nothing. Counts only, no row data.

curl http://localhost:5656/work_queues
"""

import html
import logging
from datetime import datetime, timedelta
from sqlalchemy import text

app_logger = logging.getLogger(__name__)

EMPTY = '<html><body style="margin:0"></body></html>'

PAGE = """<html><head><style>
body {{ font-family: Roboto, Helvetica, Arial, sans-serif; margin: 0.5em 1em; color: rgba(0,0,0,0.8); font-size: 14px; }}
h3 {{ margin: 0.2em 0 0.5em 0; font-weight: 500; }}
.queues {{ display: flex; flex-wrap: wrap; gap: 16px; }}
.queue {{ border: 1px solid #e0e0e0; border-radius: 6px; padding: 8px 12px; min-width: 260px; }}
.queue h4 {{ margin: 0 0 6px 0; font-weight: 500; color: #3f51b5; text-align: center; }}
.label {{ font-size: 12px; color: rgba(0,0,0,0.55); margin: 10px 0 4px 0; }}
.row {{ display: flex; align-items: center; gap: 8px; margin: 3px 0; }}
.name {{ min-width: 110px; white-space: nowrap; }}
.bar {{ height: 12px; background: #7986cb; border-radius: 2px; }}
.bar.late {{ background: #e57373; }}
.num {{ font-variant-numeric: tabular-nums; }}
</style></head><body><h3>Work queues</h3><div class="queues">{queues}</div></body></html>"""


def _task_tables(models) -> list:
    """Work queues: the task tables in the model (sys_task_<name>), each with its column names."""
    tables = []
    for name, table in sorted(models.Base.metadata.tables.items()):
        if name.startswith("sys_task_") and "task_status" in table.columns:
            tables.append((name, set(table.columns.keys())))
    return tables


def _bars(rows, late: bool = False) -> str:
    """Work queues: a small bar list, one bar per (label, count)."""
    if not rows:
        return '<div class="row">none</div>'
    top = max(count for _, count in rows) or 1
    cls = "bar late" if late else "bar"
    return "".join(f'<div class="row"><span class="name">{html.escape(str(label))}</span>'
                   f'<span class="{cls}" style="width:{max(4, int(120 * count / top))}px"></span>'
                   f'<span class="num">{count}</span></div>' for label, count in rows)


def _queue(session, name: str, columns: set) -> str:
    """Work queues: one task table's box (open by state, overdue, decided this week)."""
    open_where = "decided_on IS NULL" if "decided_on" in columns else "1=1"
    title = name[len("sys_task_"):].replace("_", " ").title()
    parts = [f"<h4>{html.escape(title)}</h4>"]

    rows = session.execute(text(f"SELECT task_status, COUNT(*) FROM {name} WHERE {open_where} "
                                f"GROUP BY task_status ORDER BY 2 DESC")).fetchall()
    parts.append('<div class="label">Open, by state</div>' + _bars([(r[0] or "(none)", r[1]) for r in rows]))
    if "claimed_by" in columns:
        claimed = session.execute(text(f"SELECT COUNT(*) FROM {name} WHERE {open_where} "
                                       f"AND claimed_by IS NOT NULL")).scalar()
        total = sum(r[1] for r in rows)
        parts.append(f'<div class="label">{claimed} of {total} open claimed</div>')

    now = datetime.now().isoformat(sep=" ")
    if "respond_by" in columns:
        late = session.execute(text(f"SELECT COUNT(*) FROM {name} WHERE {open_where} AND respond_by < :now"),
                               {"now": now}).scalar()
        late_rows = [("past due", late)]
        if "escalated_on" in columns:
            escalated = session.execute(text(f"SELECT COUNT(*) FROM {name} WHERE {open_where} "
                                             f"AND escalated_on IS NOT NULL")).scalar()
            late_rows.append(("escalated", escalated))
        parts.append('<div class="label">Overdue</div>' + _bars(late_rows, late=True))

    if "decided_on" in columns:
        since = (datetime.now() - timedelta(days=7)).isoformat(sep=" ")
        rows = session.execute(text(f"SELECT task_status, COUNT(*) FROM {name} WHERE decided_on >= :since "
                                    f"GROUP BY task_status ORDER BY 2 DESC"), {"since": since}).fetchall()
        parts.append('<div class="label">Decided, last 7 days</div>' + _bars([(r[0], r[1]) for r in rows]))
    return f'<div class="queue">{"".join(parts)}</div>'


def work_queues_page() -> str:
    """Work queues: the page, or an empty one when the project has no task tables (or any error)."""
    try:
        import safrs
        from database import models
        tables = _task_tables(models)
        if not tables:
            return EMPTY
        session = safrs.DB.session
        return PAGE.format(queues="".join(_queue(session, name, columns) for name, columns in tables))
    except Exception as e:      # the landing page must not show a traceback
        app_logger.warning(f"..work_queues: not shown: {e}")
        return EMPTY


def add_service(app, api, project_dir, swagger_host: str, PORT: str, method_decorators=[]):

    @app.route('/work_queues', methods=['GET'])
    def work_queues():
        """ API service work_queues: the task tables' counts, as a page for the Admin App's home (ui/admin/home.js) """
        return work_queues_page()

    app_logger.debug("..work_queues: /work_queues (Admin App home)")
