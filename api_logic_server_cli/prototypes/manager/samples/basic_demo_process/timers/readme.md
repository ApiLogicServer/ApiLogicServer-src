# Timers

Timers make things happen when time passes, with no user action. They are declared in code, like rules, and found at
startup, like logic and APIs.

- **`Timer`**: a name, a schedule, and a function to call: `Timer(name="nightly_summary", every="1d", calls=build_summary)`.
- **`DeadlineTimer`**: the standard kind. It finds the rows of one table whose deadline has passed, and requests an
  action on each (sets the action attribute and saves, one commit per row). Your rules and events handle the action.

```python
DeadlineTimer(name="past_due_orders", every="1d",
              table=models.Order, deadline="due_by",
              condition=lambda q: q.filter(models.Order.date_paid == None, models.Order.past_due_notified_on == None),
              action="notify_past_due",
              description="Shipped orders not paid by their due date: notify the customer")
```

`description` says, in business terms, which rows the timer looks for and what it does. It is shown in the log at
startup and on every run, so a reader of `logs/timers.log` need not decode the condition.

**To add a timer:** put a `.py` file with a `declare_timers()` function in this folder (subfolders by process are
fine, eg `order_to_cash/past_due.py`). Every `.py` here is loaded, except `system/` and files starting with `_`.

**How it starts (what bootstraps the timers):**

1. `api_logic_server_run.py` starts the server and calls `config/server_setup.py` → `api_logic_server_setup()`.
2. After LogicBank, the API and security are set up (next to the Kafka consumer), that calls
   `timers/system/runner.py` → `start(flask_app)`.
3. `start()` calls `timers/system/discovery.py` → `discover_timers()`, which loads each file here and calls its
   `declare_timers()`. Each `Timer(...)` / `DeadlineTimer(...)` adds itself to the registry (`timers/system/timer.py`).
4. `start()` logs the timers found, registers `POST /timers/run[/<name>]`, and, per `TIMER_MODE`, starts the
   background thread.
5. Each run (thread or endpoint) goes through `runner.run_timer()`: it sets `user=timer, run=<name>@<start time>` for the logic
   log (read by `config/activate_logicbank.py`), calls the timer's `run()`, and logs the result.

**When they run** (`TIMER_MODE`, env or `config/default.env`). The defaults are for dev and test, on one server:

| Mode | What runs the timers |
|---|---|
| `in_process` (default) | A background thread checks every `TIMER_CHECK_SECONDS` (60) and runs the timers that are due |
| `external` | Nothing in the server; an external scheduler calls `POST /timers/run/<name>`, one entry per timer |
| `off` | Nothing |

`POST /timers/run/<name>` runs one timer now (tests use it). `POST /timers/run` runs every timer that is due
(`in_process` only).

**Clusters and production** (several workers or replicas):

1. **Set `TIMER_MODE=external` on every replica.** With `in_process`, each replica would start its own thread.
2. **Schedule each timer in your scheduler** (Kubernetes CronJob, GCP Cloud Scheduler), calling
   `POST /timers/run/<name>` on the service, on the timer's `every`. The scheduler decides when; a server only
   remembers its own runs, so `POST /timers/run` is refused in this mode. Eg, for `every="1d"`:

   ```yaml
   apiVersion: batch/v1
   kind: CronJob
   metadata: {name: past-due-orders}
   spec:
     schedule: "0 2 * * *"                 # daily, 02:00
     concurrencyPolicy: Forbid
     jobTemplate:
       spec:
         template:
           spec:
             restartPolicy: Never
             containers:
               - name: run
                 image: curlimages/curl
                 args: ["-fsS", "-X", "POST", "-H", "Authorization: Bearer $(TIMER_TOKEN)",
                        "http://<service>:5656/timers/run/past_due_orders"]
                 env: [{name: TIMER_TOKEN, valueFrom: {secretKeyRef: {name: timer-credentials, key: token}}}]
   ```

3. **Give the scheduler a login** when security is enabled (a service account, its token in a secret, as above).
4. **Overlaps are safe.** If two runs overlap (a manual call, a retry), each row is re-read with the condition and
   locked before its action is requested; a row another run holds, or that no longer qualifies, is skipped.
5. **Run ids include the host** (`past_due_orders@2026-12-23T02:00:00/<pod>`), so you can tell replicas apart in the logs.

6. **Deferred Kafka messages** (a project with a `sys_outbox` table) have a timer you did not write: `outbox_retry`, every
   minute. With `external`, schedule it too. With `off`, a message that fails to send is not retried. It logs only the runs
   that found something to send.

**Testing a deadline (debug services)** - no waiting: back-date one row and run its timer on it. Development only
(`APILOGICPROJECT_TIMER_DEBUG = true` in `config/default.env`), DeadlineTimers only:

```bash
curl http://localhost:5656/timers/debug/past_due_orders                  # the rows the timer could act on
curl -X POST "http://localhost:5656/timers/debug/past_due_orders?key=2"  # back-date order 2, run the timer on it
```

The POST sets the row's deadline to just past with a direct UPDATE (no rules run: as if time had passed), runs the
timer for that row only, and returns the outcome and the row after. A row that does not meet the condition is refused,
unchanged. It changes the data: the first call saves an SQLite database as `database/db_before_timer_debug.sqlite`
(to restore: stop the server, copy it over `database/db.sqlite`). Behave tests use the same POST. Or ask the AI:
"simulate a missed deadline".

**Logs:** `timer_logger` (`logs/als.log`) shows each run: started, each row and its action, and
`1 rows found, 1 done, 0 failed`. What each row's action did is in the logic log, under `user=timer, run=<name>@<start time>`.

**The one clock:** use `now()` and `today()` from `timers.system.timer` in rules and events, so timers, events and
constraints agree on the time.
