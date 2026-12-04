"""
Use case: Order Clone

Clone a multi-row business object (Order + its Items) by setting CloneFromOrder.
"""

from logic_bank.exec_row_logic.logic_row import LogicRow
from logic_bank.logic_bank import Rule
from database.models import *


def declare_logic():

    def clone_order(row: Order, old_row: Order, logic_row: LogicRow):
        """ #als: clone multi-row business object

        Order event: when CloneFromOrder becomes set (when_condition, below: once, not on later updates), copies the OrderDetailList of that Order (the Order
        relationship) into this one. The copied Items run their own rules, so this Order's AmountTotal
        and the Customer's Balance adjust. nest_level == 0 limits it to the Order the client saved.

        Args:
            row (Order): the Order being saved, with CloneFromOrder set
            old_row (Order): prior values (None on insert)
            logic_row (LogicRow): bundles curr/old row; copy_children() inserts the copies
        """
        if logic_row.nest_level == 0:
            which = ["OrderDetailList"]
            logic_row.copy_children(copy_from=row.Order,
                                    which_children=which)
    Rule.row_event(on_class=Order, calling=clone_order,
                   when_condition=lambda row: row.CloneFromOrder is not None,  # once, when set (insert or update)
                   name="clone_order")
