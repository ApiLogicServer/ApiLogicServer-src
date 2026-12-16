"""
Feature: Copy and Timeout

**R20. Copy.** Copying a declaration makes a new DRFT declaration for a new shipment number, with the same agency, port,
declared value, remarks, lines and parties, and a link to the original. The submit time and release date are not copied.

**R21. Timeout.** A declaration in SUBM with no response from the authority 4 hours after its submit time moves to TMOT.
The scheduler checks every 15 minutes.

version: 1.0
created: 2026-12-15
created_by: claude-opus-5-5
"""

from logic_bank.exec_row_logic.logic_row import LogicRow
from logic_bank.logic_bank import Rule
from database import models


def declare_logic():
    # R20
    def copy_declaration(row: models.CUSTDECL, old_row: models.CUSTDECL, logic_row: LogicRow):
        """CUSTDECL event: a new declaration that names CLONED_FROM_OID takes that declaration's agency, port, declared
        value and remarks (where not given), and copies its lines and parties. The new row starts DRFT (Rule.state's
        initial state); the submit time and release date are not copied."""
        original = logic_row.session.get(models.CUSTDECL, row.CLONED_FROM_OID)
        for column in ('AGENCY_CD', 'ENTRY_PORT_CD', 'DECLARED_VALUE_AMT', 'REMARKS_TXT'):
            if getattr(row, column) in (None, ''):
                setattr(row, column, getattr(original, column))
        logic_row.copy_children(copy_from=original, which_children=["CUSTDECLLINEList", "CUSTDECLPARTYList"])

    Rule.row_event(on_class=models.CUSTDECL, calling=copy_declaration, name="copy_declaration",
                   when_condition=lambda row, logic_row: logic_row.is_inserted() and row.CLONED_FROM_OID is not None)

    # R21: the timeout is the transition SUBM --timeout [overdue]--> TMOT (Rule.state, CUSTDECL.STATUS_CD_state; the
    # condition overdue reads SysConfig.timeout_hours). The 15-minute scheduler calls the scan in
    # api/api_discovery/declaration_timeout_scan.py, which requests the action for each declaration due.
