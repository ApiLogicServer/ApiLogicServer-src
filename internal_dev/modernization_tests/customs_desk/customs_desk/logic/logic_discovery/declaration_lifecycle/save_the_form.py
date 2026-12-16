"""
Feature: Save the Form

**R1. Editable only while with the broker.** A declaration, its lines and its parties can be changed only in status DRFT,
REJD or TMOT; otherwise the save fails with "cannot be changed in status ...".

**R2. A blank field keeps the stored value.** On save, a blank entry port, agency or remarks keeps the stored value; a
declared value of 0 also counts as blank.

**R3. Lines and parties are the grid.** Saving replaces the declaration's lines (numbered 1, 2, ... in order) and
parties. [simplified] In the API this is ordinary inserts, updates and deletes of the child rows.

**R4. Last updated.** Every save stamps the user and time.

version: 1.0
created: 2026-12-16T04:44:15Z
created_by: claude-opus-5-5 (customs_desk modernization test, build only)
"""

from logic_bank.logic_bank import Rule
from logic_bank.extensions.rule_extensions import RuleExtension
from database import models

EDITABLE = ('DRFT', 'REJD', 'TMOT')   # R1: with the broker


def declare_logic():
    """Save the Form: the lock (R1) and keep-if-blank (R2). R3 is the API's CRUD; R4 is stamping (system/all_classes_stamping.py)."""

    # R1 the lock: the columns a user edits (lines and parties show as the counts and total they adjust); actions change others
    Rule.constraint(validate=models.CUSTDECL, as_condition=lambda row, logic_row: logic_row.is_inserted() or logic_row.old_row.STATUS_CD in EDITABLE or not logic_row.are_attributes_changed([models.CUSTDECL.SHIPMENT_NBR, models.CUSTDECL.AGENCY_CD, models.CUSTDECL.ENTRY_PORT_CD, models.CUSTDECL.DECLARED_VALUE_AMT, models.CUSTDECL.REMARKS_TXT, models.CUSTDECL.LINE_CNT, models.CUSTDECL.LINE_TOTAL_AMT, models.CUSTDECL.IMPORTER_CNT, models.CUSTDECL.VENDOR_CNT]),
                    error_msg="Declaration {row.SHIPMENT_NBR} cannot be changed in status {row.STATUS_CD}", name="declaration_locked")
    Rule.constraint(validate=models.CUSTDECLLINE, as_condition=lambda row, logic_row: row.DECL_O.STATUS_CD in EDITABLE or (not logic_row.is_inserted() and not logic_row.are_attributes_changed([models.CUSTDECLLINE.LINE_NBR, models.CUSTDECLLINE.HS_CD, models.CUSTDECLLINE.ORIGIN_CTRY_CD, models.CUSTDECLLINE.QTY, models.CUSTDECLLINE.UNIT_VALUE_AMT])),
                    error_msg="Line {row.LINE_NBR} cannot be changed in status {row.DECL_O.STATUS_CD}", name="line_locked")
    Rule.constraint(validate=models.CUSTDECLPARTY, as_condition=lambda row, logic_row: row.DECL_O.STATUS_CD in EDITABLE or (not logic_row.is_inserted() and not logic_row.are_attributes_changed([models.CUSTDECLPARTY.PARTY_TYPE_CD, models.CUSTDECLPARTY.PARTY_NM, models.CUSTDECLPARTY.ADDR_LINE1_TXT, models.CUSTDECLPARTY.CITY_NM, models.CUSTDECLPARTY.CTRY_CD, models.CUSTDECLPARTY.PROV_CD, models.CUSTDECLPARTY.POSTAL_CD, models.CUSTDECLPARTY.EMAIL_ADDR])),
                    error_msg="Party {row.PARTY_NM} cannot be changed in status {row.DECL_O.STATUS_CD}", name="party_locked")

    # R2 keep if blank (an early event, so the other rules see the restored values)
    RuleExtension.keep_old_if_empty(on=models.CUSTDECL, columns=[models.CUSTDECL.ENTRY_PORT_CD, models.CUSTDECL.AGENCY_CD, models.CUSTDECL.REMARKS_TXT], zero_is_empty=[models.CUSTDECL.DECLARED_VALUE_AMT], name="keep_blank_header_fields")
