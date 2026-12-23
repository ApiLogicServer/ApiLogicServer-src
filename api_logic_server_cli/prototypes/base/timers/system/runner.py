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
"""
import logging
import os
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
    timer_logger.info(f"\nTimer {run_id}: started (by {trigger})")
    session = safrs.DB.session
    try:
        summary = timer.run(session, timer_logger)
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
    timer_logger.info(f"\nTimers: mode {mode}, {len(registry)} timer(s) from {files}")
    for name, timer in registry.items():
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

    if mode == "in_process" and registry:
        if flask_app.debug and os.environ.get("WERKZEUG_RUN_MAIN") != "true":
            timer_logger.info("Timers: Flask reloader parent process - the thread starts in the serving process")
            return
        check_seconds = int(os.getenv("TIMER_CHECK_SECONDS", "60"))
        threading.Thread(target=_loop, args=(flask_app, check_seconds), daemon=True, name="timers").start()
        timer_logger.info(f"Timers: checking every {check_seconds}s")
