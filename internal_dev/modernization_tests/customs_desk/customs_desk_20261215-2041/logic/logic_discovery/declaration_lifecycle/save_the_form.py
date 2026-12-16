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
created: 2026-12-15
created_by: claude-opus-5-5
"""

from logic_bank.logic_bank import Rule
from logic_bank.extensions.rule_extensions import RuleExtension
from database import models

EDITABLE = ('DRFT', 'REJD', 'TMOT')   # the states in which the declaration is with the broker (R1)


def declare_logic():
    # R1: the lock, one constraint per table. The header's counts and total change when a line or party is added,
    # changed or deleted, so the header's lock also rejects child deletes. The children are gated on their own change.
    Rule.constraint(validate=models.CUSTDECL, as_condition=lambda row, logic_row: logic_row.is_inserted() or logic_row.old_row.STATUS_CD in EDITABLE or not logic_row.are_attributes_changed([models.CUSTDECL.SHIPMENT_NBR, models.CUSTDECL.AGENCY_CD, models.CUSTDECL.ENTRY_PORT_CD, models.CUSTDECL.DECLARED_VALUE_AMT, models.CUSTDECL.REMARKS_TXT, models.CUSTDECL.CLONED_FROM_OID, models.CUSTDECL.LINE_CNT, models.CUSTDECL.LINE_TOTAL_AMT, models.CUSTDECL.PARTY_CNT]),
                    error_msg="Declaration {row.SHIPMENT_NBR} cannot be changed in status {row.STATUS_CD}", name="declaration_locked")
    Rule.constraint(validate=models.CUSTDECLLINE, as_condition=lambda row, logic_row: row.DECL_O.STATUS_CD in EDITABLE or not ( logic_row.is_inserted() or logic_row.are_attributes_changed([models.CUSTDECLLINE.LINE_NBR, models.CUSTDECLLINE.HS_CD, models.CUSTDECLLINE.ORIGIN_CTRY_CD, models.CUSTDECLLINE.QTY, models.CUSTDECLLINE.UNIT_VALUE_AMT]) ),
                    error_msg="Line {row.LINE_NBR}: the declaration cannot be changed in status {row.DECL_O.STATUS_CD}", name="line_locked")
    Rule.constraint(validate=models.CUSTDECLPARTY, as_condition=lambda row, logic_row: row.DECL_O.STATUS_CD in EDITABLE or not ( logic_row.is_inserted() or logic_row.are_attributes_changed([models.CUSTDECLPARTY.PARTY_TYPE_CD, models.CUSTDECLPARTY.PARTY_NM, models.CUSTDECLPARTY.ADDR_LINE1_TXT, models.CUSTDECLPARTY.CITY_NM, models.CUSTDECLPARTY.CTRY_CD, models.CUSTDECLPARTY.PROV_CD, models.CUSTDECLPARTY.POSTAL_CD, models.CUSTDECLPARTY.EMAIL_ADDR]) ),
                    error_msg="Party {row.PARTY_NM}: the declaration cannot be changed in status {row.DECL_O.STATUS_CD}", name="party_locked")
    Rule.count(derive=models.CUSTDECL.PARTY_CNT, as_count_of=models.CUSTDECLPARTY)   # R1: a party delete changes the header

    # R2: a blank (or zero) incoming value keeps the stored one. An early event: the other rules see the kept values.
    RuleExtension.keep_old_if_empty(on=models.CUSTDECL, columns=[models.CUSTDECL.ENTRY_PORT_CD, models.CUSTDECL.AGENCY_CD, models.CUSTDECL.REMARKS_TXT], zero_is_empty=[models.CUSTDECL.DECLARED_VALUE_AMT], name="keep_stored_values")

    # R3: no rule - the grid is ordinary inserts, updates and deletes of CUSTDECLLINE / CUSTDECLPARTY (locked by R1)
    # R4: stamping, configured once for every table: logic/logic_discovery/system/all_classes_stamping.py
