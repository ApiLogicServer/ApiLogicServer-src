"""
Feature: Authority Response

**R18. Response.** Each response from the authority (`message_formats/authority_response_in.json`) is stored, and moves
the declaration: ACK to ACKD, REJ to REJD, HLD to HELD, REL to RELS. A release also sets the release date to the
response time. A response that is not an allowed transition (R8) is kept, the status does not change, and the activity
says it was ignored.

version: 1.0
created: 2026-12-15
created_by: claude-opus-5-5
"""

import datetime
from logic_bank.exec_row_logic.logic_row import LogicRow
from logic_bank.logic_bank import Rule
from database import models

RESPONSE_ACTION = {'ACK': 'acknowledge', 'REJ': 'reject', 'HLD': 'hold', 'REL': 'release'}   # response code -> action


def declare_logic():

    def apply_response(row: models.AUTHRESPONSE, old_row: models.AUTHRESPONSE, logic_row: LogicRow):
        """AUTHRESPONSE event: a stored response requests its action on the declaration (ACK acknowledge, REJ reject,
        HLD hold, REL release, which also sets RELEASE_DT to the response time); Rule.state changes the status and
        records the activity. A response with no transition from the declaration's status is kept, the status stays,
        and an activity row says it was ignored."""
        decl = row.DECL_O
        action = RESPONSE_ACTION.get(row.RESP_CD)
        allowed = action is not None and Rule.state_allows(decl, models.CUSTDECL.STATUS_CD, action)   # a peek: changes nothing
        if allowed:
            decl_logic_row = logic_row.user_row_update(row=decl, ins_upd_dlt="upd")
            decl.status_action = action
            if action == 'release':
                decl.RELEASE_DT = row.RESP_TMSTP.date() if row.RESP_TMSTP else datetime.date.today()
            decl_logic_row.update(reason=f"authority response {row.RESP_CD}")
        else:
            activity = logic_row.new_logic_row(models.CUSTDECLACTIVITY)
            activity.row.DECL_OID = row.DECL_OID
            activity.row.ACT_TYPE_CD = 'RESPONSE'
            activity.row.OLD_STATUS_CD = decl.STATUS_CD
            activity.row.NEW_STATUS_CD = decl.STATUS_CD
            activity.row.ACT_DESC = f"response {row.RESP_CD} ignored: not allowed in status {decl.STATUS_CD}"
            activity.insert(reason="response ignored")       # USER_ID and ACT_TMSTP: formulas (declaration_status.py)

    Rule.row_event(on_class=models.AUTHRESPONSE, calling=apply_response, name="apply_response",
                   when_condition=lambda row, logic_row: logic_row.is_inserted())
    Rule.constraint(validate=models.CUSTDECL, as_condition=lambda row, logic_row: row.status_action == 'release' or (not row.RELEASE_DT if logic_row.is_inserted() else not logic_row.are_attributes_changed([models.CUSTDECL.RELEASE_DT])),
                    error_msg="Declaration {row.SHIPMENT_NBR}: the release date is set only by a release response", name="release_date_by_release")

    def publish_authority_response(row: models.AuthorityResponseMsg, old_row, logic_row: LogicRow):
        """AuthorityResponseMsg event: publishes the raw blob to authority_response_processed after Tx 1 commits, so
        Consumer 2 can parse it in a clean Tx 2 (2-message pattern)."""
        if row.is_processed:
            # debug path: process_authority_response_payload() already ran Tx 2 inline - do NOT re-publish
            logic_row.log(f"publish_authority_response: skipping re-publish - blob.id={row.id} already is_processed=True (debug path)")
            return
        import integration.kafka.kafka_producer as kafka_producer
        if not kafka_producer.kafka_available():
            logic_row.log("publish_authority_response: Kafka not configured or broker not reachable - skipping publish")
            return
        kafka_producer.producer.produce(topic='authority_response_processed', key=str(row.id), value=row.payload.encode('utf-8'))
        kafka_producer.producer.flush(timeout=10)

    Rule.after_flush_row_event(on_class=models.AuthorityResponseMsg, calling=publish_authority_response,
                               if_condition=lambda row, logic_row: logic_row.is_inserted() and bool(row.payload), name="authority_response_publish")
