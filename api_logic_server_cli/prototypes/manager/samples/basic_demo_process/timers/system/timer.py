"""
Timer: a name, a schedule, and a function to call.  General purpose; needs no tables.

    Timer(name="nightly_summary", every="1d", calls=build_summary)    # build_summary(session) -> optional message

Declaring a Timer only registers it (like Rule.sum); timers/system/runner.py decides when it runs.
See timers/readme.md.
"""
import contextvars
import datetime
import re

registry: dict = {}
""" name -> Timer, filled as timers/ declaration files are loaded """

timer_context = contextvars.ContextVar("timer_context", default=None)
""" set by the runner while a timer runs; config/activate_logicbank.py log_context() shows it in the logic log """


def now() -> datetime.datetime:
    """ The one clock: timers, events and constraints read the time from here. """
    return datetime.datetime.now()


def today() -> datetime.date:
    return now().date()


def parse_every(every: str) -> int:
    """ '30s', '5m', '1h', '1d' -> seconds """
    match = re.fullmatch(r"\s*(\d+)\s*([smhd])\s*", str(every))
    if not match:
        raise ValueError(f"Timer every='{every}': use a number and s, m, h or d (eg, '1h')")
    return int(match.group(1)) * {"s": 1, "m": 60, "h": 3600, "d": 86400}[match.group(2)]


class Timer:

    def __init__(self, name: str, every: str, calls=None, description: str = None, quiet: bool = False):
        if name in registry:
            raise ValueError(f"Timer '{name}' is declared twice")
        self.name = name
        self.every = every
        self.every_seconds = parse_every(every)
        self.calls = calls
        self.description = description      # what it does, in business terms (from the requirement); shown in the log
        self.quiet = quiet                  # log a run only if it did something (its function returned a summary)
        self.last_run: datetime.datetime = None
        registry[name] = self

    def is_due(self, at: datetime.datetime) -> bool:
        return self.last_run is None or (at - self.last_run).total_seconds() >= self.every_seconds

    def describe(self) -> str:
        return f"every {self.every}, calls {getattr(self.calls, '__name__', self.calls)}"

    def run(self, session, logger) -> str:
        """ Call the function in one transaction; returns the summary for the run log. """
        result = self.calls(session)
        session.commit()
        return str(result) if result is not None else (None if self.quiet else "done")
