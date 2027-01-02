"""
Deferred send: a message is saved with the data, and sent after the commit.

    kafka_producer.publish_kafka_message(topic="order_shipped", logic_row=logic_row, deferred=True)

1. save():      the rule's message becomes a sys_outbox row, in the transaction of the row it announces: both are
                saved, or neither is.
2. after_commit: the message is sent at once, and its row marked Sent.
3. outbox_retry: a timer, every minute, sends what is still Pending (Kafka was down, or the server stopped).

So a message is never sent for a transaction that failed, is not lost when Kafka is down, and is not received before
the data is committed.  Messages with the same topic and key are sent in order.  Delivery is AT LEAST ONCE: if the server
stops between the send and marking the row, the message is sent again.  Receivers must accept a duplicate.

The table, in the same database as the rows it announces (one per database that sends messages):

    CREATE TABLE sys_outbox (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        topic TEXT NOT NULL,
        message_key TEXT,
        payload TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'Pending',   -- Pending, Sent, or Not Configured (no Kafka when it was saved: never sent)
        created_on DATETIME NOT NULL,
        claimed_on DATETIME,                      -- a sender has it (ignored after a minute: that sender stopped)
        sent_on DATETIME,
        attempts INTEGER NOT NULL DEFAULT 0,
        last_error TEXT);

You do not normally need to alter this file.
"""
import datetime
import logging
import os

import sqlalchemy
from sqlalchemy import event, inspect, insert, select, update
from sqlalchemy.orm import Session, object_session

logger = logging.getLogger('integration.kafka')

TABLE_NAME = "sys_outbox"
PENDING, SENT, NOT_CONFIGURED = "Pending", "Sent", "Not Configured"
RETRY_SECONDS = int(os.getenv("OUTBOX_RETRY_SECONDS", "60"))
""" the timer leaves younger rows to after_commit; also, how long a claim holds """
SEND_TIMEOUT = 3
""" seconds a user may wait for Kafka after the commit; the timer retries """
BATCH = 500
_SESSION_KEY = "outbox_saved"
_producer = None


def _now() -> datetime.datetime:
    return datetime.datetime.now()


def outbox_class(for_class):
    """ The mapped sys_outbox class in the same database as for_class, or None. """
    bind_key = getattr(for_class, "__bind_key__", None)
    for mapper in inspect(for_class).registry.mappers:
        if mapper.local_table.name.lower() == TABLE_NAME and getattr(mapper.class_, "__bind_key__", None) == bind_key:
            return mapper.class_
    return None


def outbox_classes() -> list:
    """ Every mapped sys_outbox class: one per database that sends messages. """
    from database import models
    any_class = next((c for c in vars(models).values() if isinstance(c, type) and hasattr(c, "__table__")), None)
    if any_class is None:
        return []
    return [m.class_ for m in inspect(any_class).registry.mappers if m.local_table.name.lower() == TABLE_NAME]


def _kafka_configured() -> bool:
    from integration.kafka import kafka_producer
    if kafka_producer.producer is not None:
        return True
    try:
        from config.config import Args
        return bool(Args.instance.kafka_producer)
    except Exception:           # outside the server (eg, a test data script)
        return False


def save(topic: str, key: str, payload: str, logic_row) -> str:
    """ Save the message in logic_row's transaction; returns a note for the log.

    Runs during after_flush, too late to add a row through the ORM: so, an insert on the session's own connection. """
    row = logic_row.row
    a_class = outbox_class(type(row))
    if a_class is None:
        raise ValueError(f"deferred=True for topic '{topic}' needs a {TABLE_NAME} table in the database of "
                         f"{type(row).__name__}: see integration/kafka/outbox.py")
    session = object_session(row) or logic_row.session
    table = a_class.__table__
    configured = _kafka_configured()
    connection = session.connection(bind_arguments={"mapper": inspect(a_class)})
    result = connection.execute(insert(table).values(
        topic=topic, message_key=key, payload=payload, created_on=_now(), attempts=0,
        status=PENDING if configured else NOT_CONFIGURED))
    if not configured:
        return "saved in sys_outbox, not sent [Note: **Kafka not enabled**]"
    session.info.setdefault(_SESSION_KEY, []).append((connection.engine, table, result.inserted_primary_key[0]))
    return "saved in sys_outbox, sent after commit"


@event.listens_for(Session, "after_commit")
def _after_commit(session):
    """ The data is saved: send its messages.  Never raises: the user's transaction has succeeded. """
    if _SESSION_KEY not in session.info or session.in_nested_transaction():     # a savepoint is not the commit
        return
    for engine, table, id in session.info.pop(_SESSION_KEY):
        try:
            _send_through(engine, table, id)
        except Exception as e:
            logger.error(f"outbox: message {id} not sent, the outbox_retry timer will send it: {e}")


@event.listens_for(Session, "after_rollback")
def _after_rollback(session):
    if not session.in_nested_transaction():     # a savepoint: its rows are gone, but the others will still be committed
        session.info.pop(_SESSION_KEY, None)


def _send_through(engine, table, id):
    """ Send message id, after any earlier unsent messages with its topic and key (they go in order). """
    with engine.connect() as connection:
        mine = connection.execute(select(table.c.topic, table.c.message_key).where(table.c.id == id)).first()
        if mine is None:
            return
        ids = connection.execute(select(table.c.id).where(
            table.c.topic == mine.topic, table.c.message_key == mine.message_key,
            table.c.status == PENDING, table.c.id <= id).order_by(table.c.id)).scalars().all()
    for each_id in ids:
        if not _send_one(engine, table, each_id):
            return


def _send_one(engine, table, id) -> bool:
    """ Claim, send, and mark one message.  No transaction is open while Kafka is called.  True if it was sent. """
    from integration.kafka import kafka_producer

    if kafka_producer.producer is None or not kafka_producer.kafka_available():
        with engine.begin() as connection:
            connection.execute(update(table).where(table.c.id == id, table.c.status == PENDING)
                               .values(last_error="Kafka broker not reachable"))
        logger.warning(f"outbox: message {id} waits: Kafka broker not reachable")
        return False
    claimed_on = _now()
    with engine.begin() as connection:       # one sender per message, also with several servers
        claimed = connection.execute(update(table).where(
            table.c.id == id, table.c.status == PENDING,
            sqlalchemy.or_(table.c.claimed_on == None, table.c.claimed_on < claimed_on - datetime.timedelta(seconds=RETRY_SECONDS)))
            .values(claimed_on=claimed_on, attempts=table.c.attempts + 1)).rowcount
        if claimed == 0:
            return False                     # another sender has it
        message = connection.execute(select(table.c.topic, table.c.message_key, table.c.payload).where(table.c.id == id)).one()
    error = _deliver(kafka_producer, message)
    with engine.begin() as connection:
        connection.execute(update(table).where(table.c.id == id).values(
            {"claimed_on": None, "last_error": error} if error else
            {"claimed_on": None, "last_error": None, "status": SENT, "sent_on": _now()}))
    if error:
        logger.error(f"outbox: message {id} to topic '{message.topic}' not delivered, will retry: {error}")
        return False
    logger.debug(f"outbox: message {id} delivered to topic '{message.topic}'\n{message.payload}")
    return True


def _outbox_producer(kafka_producer):
    """ A producer of our own, that gives up on a message after SEND_TIMEOUT: left in the queue (the default is 5
    minutes), it would be sent when Kafka is back, and again by the retry. """
    global _producer
    if _producer is None:
        _producer = kafka_producer.Producer({**kafka_producer.conf, "message.timeout.ms": SEND_TIMEOUT * 1000})
    return _producer


def _deliver(kafka_producer, message) -> str:
    """ Send to Kafka, and wait for its answer; returns the error, or None. """
    answer = {}

    def delivered(error, _):
        answer["error"] = str(error) if error else None

    try:
        producer = _outbox_producer(kafka_producer)
        producer.produce(topic=message.topic, key=message.message_key, value=message.payload, on_delivery=delivered)
        producer.flush(timeout=SEND_TIMEOUT + 1)
    except Exception as e:
        return str(e)
    error = answer.get("error", f"no answer from Kafka in {SEND_TIMEOUT} seconds")
    if error:
        kafka_producer.mark_unavailable()       # the next messages do not wait for it too
    return error


def send_pending(session) -> str:
    """ The outbox_retry timer: send what after_commit did not.  Returns None when there is nothing to do. """
    found = sent = 0
    for a_class in outbox_classes():
        table = a_class.__table__
        engine = session.get_bind(inspect(a_class))
        engine = getattr(engine, "engine", engine)
        with engine.connect() as connection:
            rows = connection.execute(select(table.c.id, table.c.topic, table.c.message_key).where(
                table.c.status == PENDING, table.c.created_on <= _now() - datetime.timedelta(seconds=RETRY_SECONDS))
                .order_by(table.c.id).limit(BATCH)).all()
        waiting = set()                      # a topic and key whose earlier message was not sent
        for row in rows:
            found += 1
            if (row.topic, row.message_key) in waiting:
                continue
            if _send_one(engine, table, row.id):
                sent += 1
            else:
                waiting.add((row.topic, row.message_key))
    return f"{found} messages waiting, {sent} sent" if found else None


def declare_timers():
    """ Called by timers/system/runner.py: a project with a sys_outbox table gets the retry timer. """
    if outbox_classes():
        from timers.system.timer import Timer
        Timer(name="outbox_retry", every="1m", calls=send_pending, quiet=True,
              description="Kafka messages not sent when their data was saved: send them now")
