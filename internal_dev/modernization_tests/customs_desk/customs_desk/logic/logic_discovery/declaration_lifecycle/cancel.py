"""
Feature: Cancel

**R19. Cancel.** Cancelling follows R8. When the declaration had been sent (it was SUBM, ACKD or HELD), a cancel
message goes to the authority: `message_formats/cancel_out.json`.

version: 1.0
created: 2026-12-16T04:44:15Z
created_by: claude-opus-5-5 (customs_desk modernization test, build only)
"""

from logic_bank.logic_bank import Rule
from database import models
import integration.kafka.kafka_producer as kafka_producer
from integration.kafka.kafka_publish_discovery import cancel_out

SENT = ('SUBM', 'ACKD', 'HELD')


def declare_logic():
    """Cancel: the transition is Rule.state's (action cancel, declaration_status.py); the message goes only if it had been sent."""
    Rule.after_flush_row_event(on_class=models.CUSTDECL, calling=kafka_producer.send_row_to_kafka,
                               when_condition=lambda row, logic_row: row.STATUS_CD == 'CANC' and logic_row.is_updated() and logic_row.old_row.STATUS_CD in SENT,
                               with_args={"topic": "cancel_out", "mapper": cancel_out}, name="cancel_publish")
