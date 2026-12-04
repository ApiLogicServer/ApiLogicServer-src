import datetime
from decimal import Decimal
from logic_bank.exec_row_logic.logic_row import LogicRow
from logic_bank.logic_bank import Rule
from database.models import *
import api.system.opt_locking.opt_locking as opt_locking
from security.system.authorization import Grant
import logging
import requests
import traceback
from flask import jsonify
import json
from integration.row_dict_maps.Customer_Orders import Customer_Orders
from integration.kafka.kafka_publish_discovery import customer
try:
    from confluent_kafka import Producer, KafkaException
except ImportError:
    Producer = None
    KafkaException = None
    # Kafka support not available on this platform (e.g. Windows/ARM — no C compiler)
import integration.kafka.kafka_producer as kafka_producer
from integration.n8n.n8n_producer import send_n8n_message
from config.config import Config


""" Examples for integrating Kafka, n8n Webhooks, etc. """

app_logger = logging.getLogger(__name__)


# ###############################################################################
# A class can have several after_flush_row_events; each one runs.
# Order's is send_order_to_shipping, in logic_discovery/order_place/app_integration.py
# ###############################################################################

def declare_logic():

    def fn_customer_workflow(row: Customer, old_row: Customer, logic_row: LogicRow):
        """ #als: Send N8N message 
        Customer event (after flush): on insert, posts an n8n webhook (whose workflow calls the sendgrid
        email system); on every insert, update or delete, sends 5 Kafka messages, one per way of sending (see below).

        Args:
            row (Customer): inserted / changed / deleted Customer
            old_row (Customer): prior values (None on insert)
            logic_row (LogicRow): bundles curr/old row, with ins/upd/dlt logic
         """
        
        if logic_row.is_inserted():
            send_n8n_message(logic_row=logic_row)



        """ #als: Send Kafka message - 2 functions, 5 ways; best practice first

        BEST PRACTICE - publish_kafka_message (the EAI publish pattern; what the AI generates today):
          a. by example: mapper=customer (integration/kafka/kafka_publish_discovery/customer.py) declares the
             message as a sample; use this for messages another system consumes
          b. key only: no mapper; sends the primary key, for consumers that read the row back through the API

        ALTERNATIVES - send_kafka_message (older, still supported; the message is wrapped in a root name):
          c. logic_row only: every column of the row; quick, but the message changes whenever the schema does
          d. payload=<dict>: a dict you build in code; fine for a one-off
          e. row_dict_mapper=Customer_Orders: a RowDictMapper class; nested messages with aliases and lookups
             (also used for order_shipping, in order_place/app_integration.py)

        See integration/kafka/kafka_producer.py.
        """
        kafka_producer.publish_kafka_message(topic="customer", logic_row=logic_row, mapper=customer)   # a. by example

        kafka_producer.publish_kafka_message(topic="customer", logic_row=logic_row)                    # b. key only

        kafka_producer.send_kafka_message(logic_row=logic_row,                                         # c. row as-is
                                            kafka_topic="customer",
                                            kafka_key=str(row.Id),
                                            msg="c. logic_discovery/integration.py: Kafka, sending logic_row=logic_row")

        kafka_producer.send_kafka_message(payload={"customer_id": row.Id, "balance": row.Balance},    # d. a dict
                                            kafka_topic="customer",
                                            kafka_key=str(row.Id),
                                            msg="d. logic_discovery/integration.py: Kafka, sending payload=<dict>")

        kafka_producer.send_kafka_message(logic_row=logic_row,                                         # e. RowDictMapper
                                            row_dict_mapper=Customer_Orders,
                                            kafka_topic="customer",
                                            kafka_key=str(row.Id),
                                            msg="e. logic_discovery/integration.py: Kafka, sending with declarative mapping (row_dict_mapper=Customer_Orders)")


    def fn_employee_workflow(row: Employee, old_row: Employee, logic_row: LogicRow):
        """
        Employee event (after flush): on every insert, update or delete, posts an n8n webhook
        (whose workflow calls the sendgrid email system).
        """
        send_n8n_message(logic_row=logic_row,
                msg="1. /Webhook integration.py: n8n, sending Employee logic_row")        


    Rule.after_flush_row_event(on_class=Customer, calling=fn_customer_workflow, name="customer_workflow")
    Rule.after_flush_row_event(on_class=Employee, calling=fn_employee_workflow, name="employee_workflow")


