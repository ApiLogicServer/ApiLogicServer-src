"""
Decides when timers run, and logs each run to timer_logger (config/logging.yml).

Bootstrap: config/server_setup.py api_logic_server_setup() calls start(flask_app) once, at server startup, after
LogicBank, the API and security are set up.  start() discovers the timers (timers/system/discovery.py), registers
the endpoints, and starts the thread per TIMER_MODE.  See timers/readme.md, "How it starts".

TIMER_MODE (env or config/default.env):
    in_process (default) - a background thread checks every TIMER_CHECK_SECONDS (60) and runs the timers that are due
    external             - no thread; an external scheduler (Kubernetes CronJob, Cloud Scheduler) calls POST /timers/run
    off                  - nothing runs

POST /timers/run          runs every timer that is due (not in external mode: there, schedule each timer)
POST /timers/run/<name>   runs one timer now (tests, and the external scheduler: one entry per timer)
Both are registered in every mode except off, and require a login when security is enabled.

Debug services, for testing a deadline without waiting for it (development only: APILOGICPROJECT_TIMER_DEBUG = true
in config/default.env; false or unset registers neither).  DeadlineTimers only.

    curl http://localhost:5656/timers/debug/past_due_orders                  # the rows a test can pick
    curl -X POST "http://localhost:5656/timers/debug/past_due_orders?key=3"  # back-date row 3, run the timer on it

The POST sets the row's deadline to just past with a direct UPDATE (no rules run: as if time had passed), runs the
timer for that row only, and returns the outcome and the row after.  It changes the data: the first call saves an
SQLite database as database/db_before_timer_debug.sqlite (restore: stop the server, copy it over database/db.sqlite).
"""
import logging
import os
import shutil
import socket
import threading
import time

from flask import Flask, jsonify, request

from timers.system.timer import registry, timer_context, now
from timers.system.discovery import discover_timers

timer_logger = logging.getLogger("timer_logger")
_run_lock = threading.Lock()       # the endpoint and the thread never run timers at the same time
_started = False


def run_timer(timer, trigger: str) -> str:
    """ Run one timer in its own session, as the user 'timer', and log the run and what started it. """
    import safrs                           # safrs.DB.session: the session LogicBank is activated on
    timer.last_run = now()
    run_id = f"{timer.name}@{timer.last_run:%Y-%m-%dT%H:%M:%S}"          # unique across replicas (with the host)
    if os.getenv("TIMER_MODE", "in_process").lower() == "external":
        run_id += f"/{socket.gethostname()}"
    token = timer_context.set({"user": "timer", "run": run_id})
    started = time.time()
    quiet = getattr(timer, "quiet", False)

    def log_start():
        timer_logger.info(f"\nTimer {run_id}: started (by {trigger})")
        if timer.description:
            timer_logger.info(f"  {timer.description}")

    if not quiet:
        log_start()
    session = safrs.DB.session
    try:
        summary = timer.run(session, timer_logger)
        if quiet:
            if summary is None:
                return "nothing to do"
            log_start()
        timer_logger.info(f"Timer {run_id}: {summary} ({time.time() - started:.2f}s)")
        return summary
    except Exception as e:
        session.rollback()
        timer_logger.exception(f"Timer {run_id}: failed: {e}")
        return f"failed: {e}"
    finally:
        session.remove() if hasattr(session, "remove") else session.close()
        timer_context.reset(token)


def run_due(trigger: str) -> dict:
    with _run_lock:
        at = now()
        return {name: run_timer(timer, trigger) for name, timer in registry.items() if timer.is_due(at)}


def _loop(flask_app: Flask, check_seconds: int):
    while True:
        time.sleep(check_seconds)
        try:
            with flask_app.app_context():
                run_due("schedule, in_process thread")
        except Exception as e:                  # never let the thread die
            timer_logger.exception(f"Timers: check failed: {e}")


def run_timer_for_row(timer, key, trigger: str) -> dict:
    """ Debug: back-date one row's deadline and run the timer on that row only; returns the outcome and the row. """
    import safrs
    from sqlalchemy import inspect
    key_column = inspect(timer.table).primary_key[0]
    try:
        key = key_column.type.python_type(key)
    except Exception:
        pass
    if key not in [candidate["key"] for candidate in timer.candidates(safrs.DB.session)]:
        if safrs.DB.session.get(timer.table, key) is None:
            raise ValueError(f"no {timer.table.__name__} with {key_column.key} = {key}")
        raise LookupError(f"{timer.table.__name__} {key} does not meet the timer's condition (already handled?): "
                          f"nothing changed.  GET /timers/debug/{timer.name} lists the rows it can act on")
    backup = _backup_sqlite()
    deadline = timer.back_date(safrs.DB.session, key)
    timer_logger.info(f"\nTimer debug: {timer.table.__name__} {key}: {timer.deadline} set to {deadline} (by {trigger})")
    original_run = timer.run
    timer.run = lambda session, logger: original_run(session, logger, only_key=key)
    try:
        summary = run_timer(timer, trigger)
    finally:
        timer.run = original_run
    safrs.DB.session.expire_all()
    row = safrs.DB.session.get(timer.table, key)
    after = {attr.key: getattr(row, attr.key) for attr in inspect(timer.table).column_attrs} if row else {}
    return {"timer": timer.name, "key": key, timer.deadline: deadline, "outcome": summary,
            "row_after": {k: (str(v) if v is not None else None) for k, v in after.items()}, "backup": backup}


def _backup_sqlite() -> str:
    """ Debug: before the first back-dating, save an SQLite database (once) so the test data can be restored. """
    import safrs
    url = safrs.DB.engine.url
    if not url.drivername.startswith("sqlite") or not url.database:
        return "not saved (not SQLite)"
    target = os.path.join(os.path.dirname(url.database), "db_before_timer_debug.sqlite")
    if not os.path.exists(target):
        shutil.copyfile(url.database, target)
        timer_logger.info(f"Timer debug: saved the database as {target}")
    return target


def _debug_enabled() -> bool:
    return os.getenv("APILOGICPROJECT_TIMER_DEBUG", "").strip().lower() in ("1", "true", "yes", "on")


def _require_login():
    if os.getenv("SECURITY_ENABLED", "false").lower() in ["true", "1", "yes"]:
        from flask_jwt_extended import verify_jwt_in_request
        verify_jwt_in_request()


def start(flask_app: Flask):
    """ Called once from config/server_setup.py: discover the timers, register the endpoints, start per TIMER_MODE. """
    global _started
    if _started:
        return
    _started = True
    mode = os.getenv("TIMER_MODE", "in_process").lower()
    if mode == "off":
        timer_logger.info("\nTimers: off (TIMER_MODE=off)")
        return
    files = discover_timers()
    try:                                         # retries deferred Kafka messages, if the project has a sys_outbox table
        from integration.kafka import outbox
        outbox.declare_timers()
    except ImportError:
        pass                                     # project without integration/kafka/outbox.py
    timer_logger.info(f"\nTimers: mode {mode}, {len(registry)} timer(s) from {files}")
    for name, timer in registry.items():
        if timer.description:
            timer_logger.info(f"  {name}: {timer.description}")
            timer_logger.info(f"      {timer.describe()}")
        else:
            timer_logger.info(f"  {name}: {timer.describe()}")

    @flask_app.route("/timers/run", methods=["POST"])
    def timers_run_due():
        _require_login()
        if mode == "external":     # "due" is kept in each server's memory: with replicas, the scheduler decides
            return jsonify({"error": "TIMER_MODE=external: schedule each timer, POST /timers/run/<name>",
                            "timers": {name: timer.every for name, timer in registry.items()}}), 409
        return jsonify(run_due(f"{request.method} {request.path}"))

    @flask_app.route("/timers/run/<name>", methods=["POST"])
    def timers_run_one(name):
        _require_login()
        if name not in registry:
            return jsonify({"error": f"no timer named '{name}'", "timers": list(registry)}), 404
        with _run_lock:
            return jsonify({name: run_timer(registry[name], f"{request.method} {request.path}")})

    if _debug_enabled():
        from timers.system.deadline_timer import DeadlineTimer

        def _deadline_timer(name):
            timer = registry.get(name)
            if not isinstance(timer, DeadlineTimer):
                deadline_timers = [n for n, t in registry.items() if isinstance(t, DeadlineTimer)]
                return None, (jsonify({"error": f"no DeadlineTimer named '{name}'", "timers": deadline_timers}), 404)
            return timer, None

        @flask_app.route("/timers/debug/<name>", methods=["GET"])
        def timers_debug_candidates(name):
            _require_login()
            timer, error = _deadline_timer(name)
            if error:
                return error
            import safrs
            return jsonify({"timer": name, "table": timer.table.__name__, "deadline": timer.deadline,
                            "action": timer.action, "rows": timer.candidates(safrs.DB.session)})

        @flask_app.route("/timers/debug/<name>", methods=["POST"])
        def timers_debug_run(name):
            _require_login()
            timer, error = _deadline_timer(name)
            if error:
                return error
            key = request.args.get("key")
            if key is None:
                return jsonify({"error": "pass ?key=<primary key> (GET /timers/debug/<name> lists the rows)"}), 400
            with _run_lock:
                try:
                    return jsonify(run_timer_for_row(timer, key, f"{request.method} {request.full_path}"))
                except ValueError as e:
                    return jsonify({"error": str(e)}), 404
                except LookupError as e:
                    return jsonify({"error": str(e)}), 409
        timer_logger.info("Timers: debug services on (APILOGICPROJECT_TIMER_DEBUG): GET/POST /timers/debug/<name>")

    if mode == "in_process" and registry:
        if flask_app.debug and os.environ.get("WERKZEUG_RUN_MAIN") != "true":
            timer_logger.info("Timers: Flask reloader parent process - the thread starts in the serving process")
            return
        check_seconds = int(os.getenv("TIMER_CHECK_SECONDS", "60"))
        threading.Thread(target=_loop, args=(flask_app, check_seconds), daemon=True, name="timers").start()
        timer_logger.info(f"Timers: checking every {check_seconds}s")
