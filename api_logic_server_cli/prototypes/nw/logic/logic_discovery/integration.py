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
        email system); on every insert, update or delete, sends 3 Kafka messages, one per message format.

        Args:
            row (Customer): inserted / changed / deleted Customer
            old_row (Customer): prior values (None on insert)
            logic_row (LogicRow): bundles curr/old row, with ins/upd/dlt logic
         """
        
        if logic_row.is_inserted():
            send_n8n_message(logic_row=logic_row)



        """ #als: Send Kafka message - illustrate 3 message formats: the row, a dict, a RowDictMapper
        See also:  send_kafka_message() in integration/kafka/kafka_producer.py.
        """
        

        kafka_producer.send_kafka_message(logic_row=logic_row,
                                            kafka_topic="customer",
                                            kafka_key=str(row.Id),
                                            msg="1. /integration.py: Kafka, sending logic_row=logic_row")

        kafka_producer.send_kafka_message(payload={"customer_id": row.Id, "balance": row.Balance},
                                            kafka_topic="customer",
                                            kafka_key=str(row.Id),
                                            msg="2. logic_discovery/integration.py: Kafka, sending payload=<dict>")

        kafka_producer.send_kafka_message(logic_row=logic_row,
                                            row_dict_mapper=Customer_Orders,
                                            kafka_topic="customer",
                                            kafka_key=str(row.Id),
                                            msg="3. logic_discovery/integration.py: Kafka, sending with declarative mapping (row_dict_mapper=Customer_Orders)")


    def fn_employee_workflow(row: Employee, old_row: Employee, logic_row: LogicRow):
        """
        Employee event (after flush): on every insert, update or delete, posts an n8n webhook
        (whose workflow calls the sendgrid email system).
        """
        send_n8n_message(logic_row=logic_row,
                msg="1. /Webhook integration.py: n8n, sending Employee logic_row")        


    Rule.after_flush_row_event(on_class=Customer, calling=fn_customer_workflow, name="customer_workflow")
    Rule.after_flush_row_event(on_class=Employee, calling=fn_employee_workflow, name="employee_workflow")


