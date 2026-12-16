"""
Feature: Cancel

**R19. Cancel.** Cancelling follows R8. When the declaration had been sent (it was SUBM, ACKD or HELD), a cancel
message goes to the authority: `message_formats/cancel_out.json`.

version: 1.0
created: 2026-12-15
created_by: claude-opus-5-5
"""

from logic_bank.logic_bank import Rule
from database import models
import integration.kafka.kafka_producer as kafka_producer
from integration.kafka.kafka_publish_discovery import declaration_cancel

SENT = ('SUBM', 'ACKD', 'HELD')   # the states in which the authority has the declaration


def declare_logic():
    # Cancelling follows R8: the cancel action and its transitions are in Rule.state (CUSTDECL.STATUS_CD_state)
    Rule.after_flush_row_event(on_class=models.CUSTDECL, calling=kafka_producer.send_row_to_kafka,
                               when_condition=lambda row, logic_row: row.STATUS_CD == 'CANC' and logic_row.is_updated() and logic_row.old_row.STATUS_CD in SENT,
                               with_args={"topic": "declaration_cancel", "mapper": declaration_cancel}, name="cancel_publish")
