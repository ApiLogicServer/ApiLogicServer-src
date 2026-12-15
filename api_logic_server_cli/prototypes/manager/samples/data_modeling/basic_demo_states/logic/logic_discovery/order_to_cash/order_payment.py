"""
Order Payment: an Order transitions through payment states,
by actions (buttons on the Order form)
    1. A new Order is Unpaid.
    2. Invoice: an Unpaid Order goes to Invoiced.
       It must be Submitted (fulfillment) first.
    3. Pay: an Invoiced Order goes to Paid.

version: 1.0
created: 2026-12-14T20:50:00
created_by: claude-opus-5-5 (Claude Code)
"""

from logic_bank.logic_bank import Rule
from database import models


def declare_logic():
    """Business logic rules for Order Payment (Rule.state)."""

    # 1, 2, 3: the transitions.
    # Rule.state derives payment_status from the transition rows of SysPaymentTransition.
    # payment_action is the button pressed ('invoice', 'pay'): not a column. The Order's action methods set it
    # (or a PATCH of it), the rules below read it in the same transaction, and it is cleared after.
    Rule.state(column=models.Order.payment_status, action="payment_action", transitions=models.SysPaymentTransition)

    # 2. Invoice: the Order must be Submitted first
    Rule.constraint(validate=models.Order, when_condition=lambda row: row.payment_action == 'invoice', as_condition=lambda row: row.fulfillment_status == 'Submitted',
                    error_msg="Order {row.id} must be Submitted before it is invoiced (it is {row.fulfillment_status})", name="submitted_before_invoice")
