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
created: 2026-12-15
created_by: claude-opus-5-5
"""

import datetime
from logic_bank.exec_row_logic.logic_row import LogicRow
from logic_bank.logic_bank import Rule
from database import models
from logic.logic_discovery.system.all_classes_stamping import current_user_id

ACTIVITY_TYPE = {'submit': 'SUBMIT', 'cancel': 'CANCEL', 'timeout': 'TIMEOUT',      # R10: the activity type of each action
                 'acknowledge': 'RESPONSE', 'reject': 'RESPONSE', 'hold': 'RESPONSE', 'release': 'RESPONSE'}


def declare_logic():
    # R8: Rule.state derives STATUS_CD from the transition rows of SysDeclStatusTransition.
    # status_action is the button pressed or the message received ('submit', 'cancel', 'release', 'timeout', ...): not a
    # column. The CUSTDECL action methods set it (or a PATCH of it, or the authority response event), the rules below
    # read it in the same transaction, and it is cleared after.
    # overdue (R21): the timeout transition is taken only once the submit is timeout_hours old (SysConfig).
    Rule.state(column=models.CUSTDECL.STATUS_CD, action="status_action", transitions=models.SysDeclStatusTransition,
               conditions={"overdue": lambda row: row.SUBMIT_TMSTP is not None and row.SUBMIT_TMSTP <= datetime.datetime.now() - datetime.timedelta(hours=models.SysConfig.current().timeout_hours)},
               error_msg="Cannot move declaration {row.SHIPMENT_NBR}: {msg}")

    # R9: the description follows the status (a foreign key to MASTER_CODE: an unknown code fails as a Missing Parent)
    Rule.copy(derive=models.CUSTDECL.STATUS_DESC, from_parent=models.MASTERCODE.CODE_DESC)

    # R10
    def record_activity(row: models.CUSTDECL, old_row: models.CUSTDECL, logic_row: LogicRow):
        """CUSTDECL event: records a CUSTDECLACTIVITY row for each save, submit, response, cancel, copy and timeout,
        with the type, the status before and after, the user and the time."""
        if row.status_action:
            act_type = ACTIVITY_TYPE.get(row.status_action, row.status_action.upper()[:10])
        elif logic_row.is_inserted() and row.CLONED_FROM_OID is not None:
            act_type = 'COPY'
        else:
            act_type = 'SAVE'
        activity = logic_row.new_logic_row(models.CUSTDECLACTIVITY)
        activity.link(to_parent=logic_row)
        activity.row.ACT_TYPE_CD = act_type
        activity.row.OLD_STATUS_CD = None if logic_row.is_inserted() else old_row.STATUS_CD
        activity.row.NEW_STATUS_CD = row.STATUS_CD
        activity.row.ACT_DESC = f"{act_type} {row.status_action or ''}".strip() + (f" (copy of {row.CLONED_FROM_OID})" if act_type == 'COPY' else "")
        activity.insert(reason=f"activity {act_type}")      # USER_ID and ACT_TMSTP: the formulas below

    Rule.commit_row_event(on_class=models.CUSTDECL, calling=record_activity, name="record_activity")

    # R10: the user and the time belong to the activity row, whoever writes it (this event, an ignored response).
    # Neither formula reads a column, so each runs once, when the row is inserted.
    def _activity_user(row: models.CUSTDECLACTIVITY, old_row, logic_row: LogicRow):
        """Derive USER_ID: the user who made the change, when the activity row is inserted."""
        return current_user_id(logic_row.session)

    Rule.formula(derive=models.CUSTDECLACTIVITY.USER_ID, calling=_activity_user)
    Rule.formula(derive=models.CUSTDECLACTIVITY.ACT_TMSTP, as_expression=lambda row: datetime.datetime.now())
