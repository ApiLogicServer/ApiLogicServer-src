"""
Process: Declaration

Audit
    1. When a Declaration's status or declared value changes,
       record an audit row with the old and new values, and when.

version: 1.0
created: 2026-12-14
created_by: claude-opus-5-5
"""

import datetime
from logic_bank.exec_row_logic.logic_row import LogicRow
from logic_bank.logic_bank import Rule
from database import models


def declare_logic():

    def audit_declaration(row: models.Declaration, old_row: models.Declaration, logic_row: LogicRow):
        """ Declaration commit event: an audit row for each update that changes status or declared_value.

        Shows the LogicRow helpers for triggered inserts:
            are_attributes_changed: the changed attributes, on update
            new_logic_row + link: a new row, linked to its parent
            set_same_named_attributes: copies like-named columns (status, declared_value)
            insert: the new row runs its own rules
        When the audit row needs only the current values, one rule does it (nw's employee_audit.py):
            RuleExtension.copy_row(copy_from=Declaration, copy_to=DeclarationAudit,
                                   copy_when=lambda logic_row: logic_row.are_attributes_changed([...]))
        """
        if logic_row.are_attributes_changed([models.Declaration.status, models.Declaration.declared_value]):
            audit = logic_row.new_logic_row(models.DeclarationAudit)
            audit.link(to_parent=logic_row)
            audit.set_same_named_attributes(logic_row)
            audit.row.old_status = old_row.status
            audit.row.old_declared_value = old_row.declared_value
            audit.row.changed_on = datetime.datetime.now().isoformat(timespec="seconds")
            audit.insert(reason="audit " + str(row.id))

    Rule.commit_row_event(on_class=models.Declaration, calling=audit_declaration, name="audit_declaration")
