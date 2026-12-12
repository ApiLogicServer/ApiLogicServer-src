"""
Process: Order to Cash

Order Payment: an Order transitions through payment states, by actions (buttons on the Order form)
    1. A new Order is Unpaid.
    2. Invoice: an Unpaid Order goes to Invoiced. It must be Submitted (fulfillment) first.
    3. Pay: an Invoiced Order goes to Paid.

version: 1.0
created: 2026-12-11T15:02:00
created_by: claude-opus-5-5 (valjhuber@gmail.com)
"""

from logic_bank.logic_bank import Rule
from database import models


def declare_logic():
    """Business logic rules for Order Payment use case."""

    # 1-3: Rule.state derives payment_status from the transition rows of SysPaymentTransition. payment_action is the
    # button pressed ('invoice', 'pay'): not a column; set by the Order's action methods (or a PATCH), then cleared.
    Rule.state(column=models.Order.payment_status, action="payment_action", transitions=models.SysPaymentTransition)

    # 2: invoice needs a Submitted Order
    Rule.constraint(validate=models.Order, when_condition=lambda row: row.payment_status == 'Invoiced',
                    as_condition=lambda row: row.fulfillment_status == 'Submitted', error_msg="Order {row.id} must be Submitted before it is Invoiced (it is {row.fulfillment_status})", name="invoice_needs_submitted")
