"""
Order Payment: an Order moves through payment states, by actions (buttons on the Order form)
    1. A new Order is Unpaid.
    2. Invoice: an Unpaid Order goes to Invoiced. It must be Submitted (fulfillment) first.
    3. Pay: an Invoiced Order goes to Paid.

version: 1.2
created: 2026-12-09T12:00:00
updated: 2026-12-10 (Rule.state: the moves are rows of payment_transition)
created_by: claude-opus-5-5
"""

from logic_bank.logic_bank import Rule
from database import models


def declare_logic():
    """Business logic rules for Order Payment."""

    # 1-3. The states and their moves are rows of payment_transition: a new Order is Unpaid; Invoice; Pay.
    Rule.state(column=models.Order.payment_status, action="payment_action", transitions=models.PaymentTransition)

    # 2. Invoice: the Order must be Submitted first
    Rule.constraint(validate=models.Order, when_condition=lambda row: row.payment_status == 'Invoiced', as_condition=lambda row: row.fulfillment_status == 'Submitted', error_msg="An Order must be Submitted before it is Invoiced (fulfillment is {row.fulfillment_status})", name="invoice_requires_submitted")
