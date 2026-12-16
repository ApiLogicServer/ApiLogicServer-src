"""
Feature: Declaration Status

**R8. Allowed transitions.** A declaration moves only along these transitions; any other change of status fails with
"Cannot move declaration from ... to ...".

| From | To |
|---|---|
| DRFT, REJD, TMOT | SUBM, CANC |
| SUBM | ACKD, REJD, HELD, RELS, TMOT, CANC |
| ACKD | HELD, RELS, REJD, CANC |
| HELD | RELS, REJD, CANC |
| RELS, CANC | (none: final) |

**R9. Status description** is the status code's description in MASTER_CODE (list DECL_STATUS); an unknown code fails.

**R10. Activity.** Every save, submit, response, cancel, copy and timeout records an activity row: type, the status
before and after, the user and the time.

version: 1.0
created: 2026-12-16T04:44:15Z
created_by: claude-opus-5-5 (customs_desk modernization test, build only)
"""

import datetime
from logic_bank.logic_bank import Rule
from logic_bank.extensions.rule_extensions import RuleExtension
from logic_bank.exec_row_logic.logic_row import LogicRow
from database import models

# R10: the activity type recorded for each action (the transient status_action); no action: a SAVE, or a COPY when a
# new declaration names the one it copies
ACTIVITY_TYPE = {"submit": "SUBMIT", "cancel": "CANCEL", "timeout": "TIMEOUT",
                 "ack": "RESPONSE", "reject": "RESPONSE", "hold": "RESPONSE", "release": "RESPONSE"}


def _activity_columns(target: LogicRow, source: LogicRow):
    """CUSTDECLACTIVITY initializer (copy_row): the activity type, and the status before and after this change."""
    row = source.row
    action = row.status_action
    if action:
        act_type = ACTIVITY_TYPE.get(action, action.upper()[:10])
    elif source.is_inserted() and row.CLONED_FROM_OID:
        act_type = "COPY"
    else:
        act_type = "SAVE"
    target.row.ACT_TYPE_CD = act_type
    target.row.OLD_STATUS_CD = None if source.is_inserted() else source.old_row.STATUS_CD
    target.row.NEW_STATUS_CD = row.STATUS_CD
    target.row.ACT_DESC = f"{act_type.lower()}" + (f" ({action})" if action else "") + \
                          (f" of {row.CLONED_FROM_OID}" if act_type == "COPY" else "")


def declare_logic():
    """Declaration Status: transitions as data (Rule.state), the status description, and the activity record."""

    # R8: Rule.state derives STATUS_CD from the transition rows of SysDeclStatusTransition.
    # status_action is the button pressed or the message received ('submit', 'cancel', 'ack', 'reject', 'hold', 'release',
    # 'timeout'): not a column. The API (PATCH status_action, or POST .../submit), the authority response event and the
    # timeout scan set it; the rules below read it in the same transaction, and it is cleared after.
    Rule.state(column=models.CUSTDECL.STATUS_CD, action="status_action", transitions=models.SysDeclStatusTransition,
               error_msg="Cannot move declaration {row.SHIPMENT_NBR}: {msg}", name="status_transitions")

    # R9: the description follows the status (re-copied when the status changes); an unknown code is a Missing Parent
    Rule.copy(derive=models.CUSTDECL.STATUS_DESC, from_parent=models.MASTERCODE.CODE_DESC)

    # R10: one activity row per save (the user's own change) and per status change (actions, responses, timeout)
    RuleExtension.copy_row(copy_from=models.CUSTDECL, copy_to=models.CUSTDECLACTIVITY,
                           copy_when=lambda logic_row: not logic_row.is_deleted() and (logic_row.nest_level == 0 or logic_row.are_attributes_changed([models.CUSTDECL.STATUS_CD])),
                           initialize_target=_activity_columns)
    # R10: who and when, for every writer of an activity row (copy_row above, the ignored-response event); a given value is kept
    Rule.formula(derive=models.CUSTDECLACTIVITY.USER_ID, as_expression=lambda row: row.USER_ID or models.SysConfig.user_id())
    Rule.formula(derive=models.CUSTDECLACTIVITY.ACT_TMSTP, as_expression=lambda row: row.ACT_TMSTP or datetime.datetime.now())
