"""
Feature: Authority Response

**R18. Response.** Each response from the authority (`message_formats/authority_response_in.json`) is stored, and moves
the declaration: ACK to ACKD, REJ to REJD, HLD to HELD, REL to RELS. A release also sets the release date to the
response time. A response that is not an allowed transition (R8) is kept, the status does not change, and the activity
says it was ignored.

version: 1.0
created: 2026-12-16T04:44:15Z
created_by: claude-opus-5-5 (customs_desk modernization test, build only)
"""

import datetime
from logic_bank.logic_bank import Rule
from logic_bank.exec_row_logic.logic_row import LogicRow
from database import models


def _publish_authority_response(row: models.AuthorityResponseMsg, old_row, logic_row: LogicRow):
    """AuthorityResponseMsg event: publishes the raw blob to authority_response_in_processed after Tx 1 commits, so
    Consumer 2 can parse it in a clean Tx 2 (2-message pattern)."""
    if row.is_processed:
        logic_row.log(f"_publish_authority_response: skipping re-publish, blob.id={row.id} already processed (debug path)")
        return
    import integration.kafka.kafka_producer as kafka_producer
    if not kafka_producer.kafka_available():
        logic_row.log("_publish_authority_response: Kafka not configured or broker not reachable, skipping publish")
        return
    kafka_producer.producer.produce(topic='authority_response_in_processed', key=str(row.id), value=row.payload.encode('utf-8'))
    kafka_producer.producer.flush(timeout=10)


def declare_logic():
    """Authority Response (inbound pipeline): when the blob arrives, and the bridge to Consumer 2."""
    Rule.formula(derive=models.AuthorityResponseMsg.received_at, as_expression=lambda row: row.received_at or datetime.datetime.now())
    Rule.after_flush_row_event(on_class=models.AuthorityResponseMsg, calling=_publish_authority_response, if_condition=lambda row, logic_row: logic_row.is_inserted() and bool(row.payload), name="authority_response_publish")
