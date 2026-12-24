"""
DeadlineTimer: sweeps one business table for rows whose deadline has passed, and requests an action on each.

    DeadlineTimer(name="past_due_orders", every="1d",
                  table=models.Order, deadline="due_by",
                  condition=lambda q: q.filter(models.Order.date_paid == None),
                  action="notify_past_due")

Requesting the action sets the row's action attribute (default 'action'; for a Rule.state column, its action
attribute, eg 'fulfillment_action') and saves, one commit per row: the same thing the action button does.
The rules and events handle the action (and clear it).  It reads the application's own tables; it adds none.
"""
import datetime
import time
from sqlalchemy import Date, DateTime, inspect
from timers.system.timer import Timer, now, today


class DeadlineTimer(Timer):

    def __init__(self, name: str, every: str, table, deadline: str, action: str,
                 condition=None, action_attribute: str = "action", description: str = None):
        super().__init__(name=name, every=every, calls=None, description=description)
        self.table = table
        self.deadline = deadline
        self.action = action
        self.condition = condition
        self.action_attribute = action_attribute
        column = getattr(table, deadline)                       # fail at startup, not at the first run
        getattr(table, action_attribute)
        self.is_date_only = isinstance(column.type, Date) and not isinstance(column.type, DateTime)

    def describe(self) -> str:
        return f"every {self.every}, {self.table.__name__}.{self.deadline} passed -> {self.action_attribute}='{self.action}'"

    def _query(self, session, cutoff):
        """ The rows whose deadline has passed and that meet the condition. """
        column = getattr(self.table, self.deadline)
        query = session.query(self.table).filter(column != None, column < cutoff)
        return self.condition(query) if self.condition is not None else query

    def candidates(self, session) -> list:
        """ Debug: the rows that meet the condition and have a deadline, passed or not (the rows a test can pick). """
        column = getattr(self.table, self.deadline)
        query = session.query(self.table).filter(column != None)
        query = self.condition(query) if self.condition is not None else query
        cutoff = today() if self.is_date_only else now()
        key_column = inspect(self.table).primary_key[0]
        return [{"key": getattr(row, key_column.key), self.deadline: str(getattr(row, self.deadline)),
                 "passed": getattr(row, self.deadline) < cutoff} for row in query.all()]

    def back_date(self, session, key) -> str:
        """ Debug: set this row's deadline to just past (a direct UPDATE: no rules run, as if time had passed). """
        key_column = inspect(self.table).primary_key[0]
        passed = today() - datetime.timedelta(days=1) if self.is_date_only else now() - datetime.timedelta(minutes=1)
        updated = (session.query(self.table).filter(key_column == key)
                   .update({getattr(self.table, self.deadline): passed}, synchronize_session=False))
        session.commit()
        if updated != 1:
            raise ValueError(f"no {self.table.__name__} with {key_column.key} = {key}")
        return str(passed)

    def run(self, session, logger, only_key=None) -> str:
        cutoff = today() if self.is_date_only else now()       # a date column is past due the day after
        key_columns = inspect(self.table).primary_key
        query = self._query(session, cutoff)
        if only_key is not None:                                # debug: this row only
            query = query.filter(key_columns[0] == only_key)
        keys = [tuple(row) for row in query.with_entities(*key_columns).all()]  # keys only
        done = failed = skipped = 0
        for key in keys:
            started = time.time()
            try:
                # Overlapping runs (a manual call, another replica): re-read this row with the condition, locked,
                # and skip it if it no longer qualifies or another run holds it.  (SQLite ignores the lock;
                # it allows one writer at a time anyway.)
                row = (self._query(session, cutoff)
                       .filter(*[column == value for column, value in zip(key_columns, key)])
                       .with_for_update(skip_locked=True)
                       .one_or_none())
                if row is None:
                    skipped += 1
                    logger.info(f"  {self.table.__name__} {key[0] if len(key) == 1 else key}: skipped (no longer qualifies, or another run has it)")
                    session.rollback()
                    continue
                setattr(row, self.action_attribute, self.action)
                session.commit()                                 # rules and events run here
                done += 1
                logger.info(f"  {self.table.__name__} {key[0] if len(key) == 1 else key}: {self.action} - done ({time.time() - started:.2f}s)")
            except Exception as e:
                session.rollback()                               # this row only; the next run retries
                failed += 1
                logger.warning(f"  {self.table.__name__} {key[0] if len(key) == 1 else key}: {self.action} - failed: {e}")
        return f"{len(keys)} rows found, {done} done, {failed} failed" + (f", {skipped} skipped" if skipped else "")
