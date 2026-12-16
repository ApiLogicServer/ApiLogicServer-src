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

# the action each response code requests (the transitions themselves are rows: SysDeclStatusTransition)
RESPONSE_ACTION = {"ACK": "ack", "REJ": "reject", "HLD": "hold", "REL": "release"}


def _apply_response(row: models.AUTHRESPONSE, old_row: models.AUTHRESPONSE, logic_row: LogicRow):
    """AUTHRESPONSE event: a stored authority response requests its action on the declaration, if the action applies
    now (Rule.state_allows); a release also sets the release date to the response time. A response whose action does
    not apply (early, late, twice, or an unknown code) is kept, the status is unchanged, and an IGNORED activity records why."""
    decl = row.DECL_O
    action = RESPONSE_ACTION.get((row.RESP_CD or "").strip().upper())
    to_state = Rule.state_allows(decl, models.CUSTDECL.STATUS_CD, action) if action else None
    if to_state:
        decl_logic_row = logic_row.user_row_update(row=decl, ins_upd_dlt="upd")
        decl.status_action = action
        if action == "release":
            decl.RELEASE_DT = row.RESP_TMSTP.date() if row.RESP_TMSTP else datetime.date.today()
        decl_logic_row.update(reason=f"authority response {row.RESP_CD}")
    else:
        why = f"unknown response code {row.RESP_CD}" if not action else f"declaration is {decl.STATUS_CD}: {row.RESP_CD} does not apply"
        logic_row.log(f"authority response ignored: {why}")
        activity = logic_row.new_logic_row(models.CUSTDECLACTIVITY)
        activity.row.DECL_OID = row.DECL_OID
        activity.row.ACT_TYPE_CD = "IGNORED"
        activity.row.OLD_STATUS_CD = decl.STATUS_CD
        activity.row.NEW_STATUS_CD = decl.STATUS_CD
        activity.row.ACT_DESC = f"authority response {row.RESP_CD} ignored: {why}"[:200]
        activity.insert(reason="authority response ignored")


def declare_logic():
    """Authority Response: each stored response requests its action (or is recorded as ignored)."""
    Rule.commit_row_event(on_class=models.AUTHRESPONSE, calling=_apply_response, when_condition=lambda row, logic_row: logic_row.is_inserted(), name="apply_response")
