"""
Process: Declaration

Copy a Declaration
    1. A Declaration can be created as a copy of another:
       its Lines and Parties are copied, and it starts as a Draft.

version: 1.0
created: 2026-12-14
created_by: claude-opus-5-5
"""

from logic_bank.exec_row_logic.logic_row import LogicRow
from logic_bank.logic_bank import Rule
from database import models


def declare_logic():

    def copy_declaration(row: models.Declaration, old_row: models.Declaration, logic_row: LogicRow):
        """ Declaration event: when copied_from_id is set on insert, copy that Declaration's Lines and Parties.

        copy_children (nw's clone_order.py) inserts each child with like-named values and links it to this row;
        the copied Lines run their rules, so amount_total and line_count follow. The new row's status comes from
        its default (Draft), not from the source.
        """
        logic_row.copy_children(copy_from=row.copied_from_, which_children=["DeclarationLineList", "PartyList"])

    Rule.row_event(on_class=models.Declaration, calling=copy_declaration, name="copy_declaration",
                   when_condition=lambda row, logic_row: logic_row.is_inserted() and row.copied_from_id is not None)
