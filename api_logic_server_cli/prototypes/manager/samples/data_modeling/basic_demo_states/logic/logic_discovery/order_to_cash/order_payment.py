"""
Order Payment: an Order moves through payment states, by actions (buttons on the Order form)
    1. A new Order is Unpaid.
    2. Invoice: an Unpaid Order goes to Invoiced. It must be Submitted (fulfillment) first.
    3. Pay: an Invoiced Order goes to Paid.

version: 1.0
created: 2026-12-10
created_by: claude-opus-5-5
"""
from logic_bank.logic_bank import Rule
from database import models


def declare_logic():
    """Business logic rules for Order Payment."""
    # 1, 2, 3: the moves are rows of payment_transition (initial Unpaid)
    Rule.state(column=models.Order.payment_status, action="payment_action", transitions=models.PaymentTransition)
    # 2: Invoice needs a Submitted Order
    Rule.constraint(validate=models.Order, when_condition=lambda row: row.payment_status == 'Invoiced', as_condition=lambda row: row.fulfillment_status == 'Submitted', error_msg="Order {row.id} must be Submitted before it is Invoiced (it is {row.fulfillment_status})", name="invoice_needs_submitted")
