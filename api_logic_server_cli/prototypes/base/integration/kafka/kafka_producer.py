"""

Version 2.3

2.3 - deferred=True on each publish function: the message is saved in sys_outbox with the data, sent right after the
    commit, and retried until it is sent.  See integration/kafka/outbox.py.

2.2 - kafka_available(): a cached broker check, so a configured-but-down broker costs one short wait
    instead of a 10 s flush on every publish (and no backlog of undeliverable messages in the producer queue).

Invoked at server start (api_logic_server_run.py -> config/setup.py)

Connect to Kafka, if KAFKA_CONNECT specified in Config.py

You do not normally need to alter this file

"""
from config.config import Args
try:
    from confluent_kafka import Producer, KafkaException
except ImportError:
    Producer = None
    KafkaException = None
    # Kafka support not available on this platform
import socket
import time
import logging, os
from logic_bank.exec_row_logic.logic_row import LogicRow
from integration.system.RowDictMapper import RowDictMapper
from flask import jsonify
import api.system.api_utils as api_utils

producer = None
""" connected producer (or null if Kafka not enabled in Config.py) """

conf = None
""" filled from config (KAFKA_CONNECT) """

_availability = {"checked": None, "up": False}
""" last broker check: when (time.monotonic) and the result """


def kafka_available(ttl: float = 30.0, timeout: float = 1.0) -> bool:
    """ Is a broker configured AND answering?  Cheap enough to call before every publish.

    No producer (KAFKA_SERVER unset) is False at once.  Otherwise the broker is asked (list_topics, `timeout`
    seconds) at most once per `ttl` seconds; in between, the last answer is used.  A failed publish marks the
    broker down (see mark_unavailable), so the next calls skip it until `ttl` has passed. """
    if producer is None:
        return False
    now = time.monotonic()
    checked = _availability["checked"]
    if checked is not None and now - checked < ttl:
        return _availability["up"]
    try:
        producer.list_topics(timeout=timeout)
        up = True
    except Exception as e:
        logger.warning(f"kafka_available: broker not reachable ({e}); publishing is skipped for {ttl:.0f}s")
        up = False
    _availability.update(checked=now, up=up)
    return up


def mark_unavailable():
    """ a publish did not get through: treat the broker as down until the next check """
    _availability.update(checked=time.monotonic(), up=False)

logger = logging.getLogger('integration.kafka')
if Producer is None:
    logger.fatal("SEVERE WARNING - KAFKA NOT AVAILABLE FOR IMPORT - DISABLED")
else:
    logger.debug("kafka_connnect imported")

def kafka_producer():
    """
    Called by api_logic_server_run>server_setup to listen on kafka using confluent_kafka

    Enabled by config.KAFKA_CONNECT (dict, of bootstrap.servers, client.id)

    Args:
        none
    """

    global producer, conf
    if Args.instance.kafka_producer:
        conf = Args.instance.kafka_producer
        if "client.id" not in conf:
            conf["client.id"] = socket.gethostname()
        # conf = {'bootstrap.servers': 'localhost:9092', 'client.id': socket.gethostname()}
        try:
            producer = Producer(conf)
            logger.debug(f'\nKafka producer connected')
        except Exception as ke:
            logger.debug(f'Kafka producer error: {ke}')
            producer = None

from sqlalchemy.inspection import inspect

def get_primary_key(logic_row: LogicRow):
    """ Return primary key for row, if it exists

    Args:
        logic_row (LogicRow): The SQLAlchemy row object

    Returns:
        dict: A dictionary with primary key column names and their values
    """
    primary_key_columns = inspect(logic_row.row).mapper.primary_key
    primary_key = {column.name: getattr(logic_row.row, column.name) for column in primary_key_columns}
    return primary_key


def send_kafka_message(kafka_topic: str, kafka_key: str = None, msg: str="", json_root_name: str = "", 
                        logic_row: LogicRow = None, row_dict_mapper: RowDictMapper = None, payload: dict = None,
                        deferred: bool = False):
    """ Send Kafka message regarding logic_row, mapped by row_dict_mapper

    * Typically called from declare_logic event

    Args:
        logic_row (LogicRow): root data to be sent
        row_dict_mapper (RowDictMapper): typically subclass of RowDictMapper, transforms row to dict
        kafka_topic (str): the kafka topic
        kafka_key (str): the kafka key
        msg (str, optional): string to log
        json_root_name (str, optional): json name for json payload root; default is logic_row.name
        deferred (bool): save the message in sys_outbox and send it after the commit (integration/kafka/outbox.py)
    """

    if '1' == os.getenv("APILOGICPROJECT_NO_FLASK", None):
        logger.debug("kafka_producer#send_kafka_message: not safrs class (e.g. database/test_data/test_data_code.py)")
        return
    
    if isinstance(payload, dict):
        row_obj_dict = payload
    elif row_dict_mapper is not None:
        row_obj_dict = row_dict_mapper().row_to_dict(row = logic_row.row)
    elif row_dict_mapper is None:
        row_obj_dict = RowDictMapper(model_class=logic_row.row.__class__).row_to_dict(row = logic_row.row)
    else:
        raise ValueError(f"send_kafka_message payload type not supported: {type(payload)}") 

    root_name = json_root_name
    if root_name == "":
        if logic_row is None:
            root_name = 'Payload'
        else:
            root_name = logic_row.name

    if kafka_key is None:
        kafka_key = str(get_primary_key(logic_row))

    log_msg = msg if msg != "" else f"Sending {root_name} to Kafka topic '{kafka_topic}'" 

    json_string = jsonify({f'{root_name}': row_obj_dict}).data.decode('utf-8')
    if deferred:
        if logic_row is None:
            raise ValueError(f"send_kafka_message topic '{kafka_topic}': deferred=True needs a logic_row (its transaction saves the message)")
        from integration.kafka import outbox
        note = outbox.save(topic=kafka_topic, key=kafka_key, payload=json_string, logic_row=logic_row)
        logic_row.log(f"{log_msg}: {note}")
        logger.debug(f'\n\n{log_msg}: {note}\n{json_string}')
        return
    if producer and kafka_available():  # enabled in config/config.py, and the broker answers
        try:
            producer.produce(value=json_string, topic=kafka_topic, key=kafka_key)
            outstanding = producer.flush(timeout=10)  # ensure message is actually sent (not just buffered)
            if outstanding > 0:
                mark_unavailable()
                logger.error(f"kafka_producer#send_kafka_message: {outstanding} messages NOT delivered to topic '{kafka_topic}'")
            else:
                logger.debug(f"kafka_producer#send_kafka_message: delivered to topic '{kafka_topic}'")
            if logic_row:
                logic_row.log(log_msg)
        except KafkaException as ke:
            logger.error(f"kafka_producer#send_kafka_message error: {ke}") 
    else:
        log_msg += " [Note: **Kafka broker not reachable** ]" if producer else " [Note: **Kafka not enabled** ]"
    if logic_row is not None:
        logic_row.log(f'{log_msg}')
    logger.debug(f'\n\n{log_msg}\n{json_string}')


def publish_kafka_message(topic: str, logic_row: LogicRow, mapper=None, deferred: bool = False):
    """
    Publish a message to a Kafka topic using the EAI publish pattern.

    Args:
        topic:      Kafka topic name
        logic_row:  the LogicRow being processed
        mapper:     optional publish mapper module from kafka_publish_discovery/
                    (must expose row_to_dict(row) → dict and import EaiPublishMapper).
                    If None, sends primary key only: {"id": 42}
        deferred:   True: save the message in sys_outbox, in this transaction, and send it after the commit; retried
                    until it is sent (integration/kafka/outbox.py).  False: send it now, before the commit; it is
                    lost if Kafka is down, and is out even if the commit then fails
    """
    import json

    if mapper is not None:
        payload = mapper.row_to_dict(logic_row.row)
    else:
        payload = get_primary_key(logic_row)

    json_string = json.dumps(payload, default=str)
    kafka_key = str(get_primary_key(logic_row))
    log_msg = f"publish_kafka_message: topic='{topic}', key={kafka_key}"

    if deferred:
        from integration.kafka import outbox
        log_msg += ": " + outbox.save(topic=topic, key=kafka_key, payload=json_string, logic_row=logic_row)
        logic_row.log(log_msg)
        logger.debug(f'\n\n{log_msg}\n{json_string}')
        return

    if producer and kafka_available():
        try:
            producer.produce(value=json_string, topic=topic, key=kafka_key)
            outstanding = producer.flush(timeout=10)
            if outstanding > 0:
                mark_unavailable()
                logger.error(f"publish_kafka_message: {outstanding} messages NOT delivered to topic '{topic}'")
            else:
                logger.debug(f"publish_kafka_message: delivered to topic '{topic}'")
        except KafkaException as ke:
            logger.error(f"publish_kafka_message error: {ke}")
    else:
        log_msg += " [Note: **Kafka broker not reachable**]" if producer else " [Note: **Kafka not enabled**]"

    if logic_row is not None:
        logic_row.log(log_msg)
    logger.debug(f'\n\n{log_msg}\n{json_string}')


def send_row_to_kafka(row: object, old_row: object, logic_row: LogicRow, with_args: dict):
    """Publish event: sends the row to the Kafka topic in with_args, for use directly as calling= (no wrapper function).

    with_args:
        topic:  the Kafka topic (required)
        mapper: optional publish mapper module from kafka_publish_discovery/ (the by-example message shape).
                Given, the message goes through publish_kafka_message: the mapped payload, the broker check, and a note
                on the logic row when Kafka is not enabled or not reachable. Omitted, the whole row is sent (as before).
        deferred: True: save the message with the data and send it after the commit (needs a sys_outbox table)

    Example (publish once, when the order is shipped):
        Rule.after_flush_row_event(on_class=models.Order, calling=kafka_producer.send_row_to_kafka,
                                   when_condition=lambda row: row.date_shipped is not None,
                                   with_args={"topic": "order_shipping", "mapper": order_shipping, "deferred": True}, name="shipping_publish")
    """
    mapper = with_args.get("mapper")
    deferred = with_args.get("deferred", False)
    if mapper is not None:
        publish_kafka_message(topic=with_args["topic"], logic_row=logic_row, mapper=mapper, deferred=deferred)
    else:
        send_kafka_message(logic_row=logic_row, kafka_topic=with_args["topic"], deferred=deferred)
