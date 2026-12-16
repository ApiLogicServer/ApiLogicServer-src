"""
Feature: Copy and Timeout

**R20. Copy.** Copying a declaration makes a new DRFT declaration for a new shipment number, with the same agency, port,
declared value, remarks, lines and parties, and a link to the original. The submit time and release date are not copied.

**R21. Timeout.** A declaration in SUBM with no response from the authority 4 hours after its submit time moves to TMOT.
The scheduler checks every 15 minutes.

version: 1.0
created: 2026-12-16T04:44:15Z
created_by: claude-opus-5-5 (customs_desk modernization test, build only)
"""

from logic_bank.logic_bank import Rule
from logic_bank.exec_row_logic.logic_row import LogicRow
from database import models

COPIED_HEADER = [models.CUSTDECL.AGENCY_CD, models.CUSTDECL.ENTRY_PORT_CD, models.CUSTDECL.DECLARED_VALUE_AMT, models.CUSTDECL.REMARKS_TXT]


def _clone(row: models.CUSTDECL, old_row: models.CUSTDECL, logic_row: LogicRow):
    """CUSTDECL event: a new declaration that names the one it copies (CLONED_FROM_OID) gets that declaration's agency,
    port, declared value and remarks (where the request left them empty), and copies of its lines and parties; the
    copies run their own rules (line values, totals, counts). Status starts DRFT (Rule.state); submit time and release date are not copied."""
    if logic_row.nest_level != 0:
        return
    original = logic_row.session.get(models.CUSTDECL, row.CLONED_FROM_OID)   # the relationship is not loaded on a pending row
    for column in COPIED_HEADER:
        if getattr(row, column.key) in (None, ""):
            setattr(row, column.key, getattr(original, column.key))
    logic_row.copy_children(copy_from=original, which_children=["CUSTDECLLINEList", "CUSTDECLPARTYList"])


def declare_logic():
    """Copy and Timeout: the copy is an ordinary insert naming the original (R20). The timeout (R21) is the action
    'timeout' (a transition row, SUBM to TMOT), requested by the scheduled scan in api/api_discovery/timeout_scan.py."""
    Rule.row_event(on_class=models.CUSTDECL, calling=_clone, when_condition=lambda row, logic_row: logic_row.is_inserted() and row.CLONED_FROM_OID is not None, name="clone_declaration")
