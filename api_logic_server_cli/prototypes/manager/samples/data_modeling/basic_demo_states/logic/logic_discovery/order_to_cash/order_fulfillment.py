"""
Order Fulfillment: an Order transitions through fulfillment states,
by actions (buttons on the Order form)
    1. A new Order is Started.
    2. Submit: a Started Order goes to Discount Review if it has more than
       10 units of green Products, otherwise to Submitted.
       The Order must have at least one Item. Record when it was submitted.
    3. Approve Discount: a Discount Review Order goes to Submitted,
       and its green Items get a 10% discount.
       Only a manager may approve.
       Record who approved it (the user name) and when.
    4. Reject Discount: a Discount Review Order goes to Submitted,
       at full price.
       Only a manager may reject.
    5. Ship: a Submitted Order goes to Shipped, and sets date_shipped.
       It must be Paid first.
    6. Cancel: a Started, Discount Review or Submitted Order goes to Cancelled.
    7. Once Submitted, the Order and its Items cannot be changed,
       except by these actions.

version: 1.0
created: 2026-12-14T20:50:00
created_by: claude-opus-5-5 (Claude Code)
"""

import datetime
from decimal import Decimal
from logic_bank.logic_bank import Rule
from database import models
from security.system.authorization import Security


def declare_logic():
    """Business logic rules for Order Fulfillment (Rule.state, and what each action does)."""

    # 1, 2, 3, 4, 5, 6: the transitions.
    # Rule.state derives fulfillment_status from the transition rows of SysFulfillmentTransition.
    # fulfillment_action is the button pressed ('submit', 'approve_discount', ...): not a column. The Order's action
    # methods set it (or a PATCH of it), the rules below read it in the same transaction, and it is cleared after.
    Rule.state(column=models.Order.fulfillment_status, action="fulfillment_action", transitions=models.SysFulfillmentTransition,
               conditions={"green": lambda row: row.green_quantity > models.SysConfig.current().discount_review_quantity})
    Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)  # 2: units of green Products
    Rule.copy(derive=models.Item.green, from_parent=models.Product.green)

    # 2. Submit: at least one Item; record when
    submitting = lambda row: row.fulfillment_action == 'submit'
    Rule.count(derive=models.Order.item_count, as_count_of=models.Item)
    Rule.constraint(validate=models.Order, when_condition=submitting, as_condition=lambda row: row.item_count > 0, error_msg="Order {row.id} must have at least one Item to submit", name="item_required_to_submit")
    Rule.formula(derive=models.Order.date_submitted, as_expression=lambda row: datetime.datetime.now(), when_condition=submitting)

    # 3, 4. Approve / Reject Discount: manager only; approve records who and when, and sets the green Items' discount
    Rule.constraint(validate=models.Order, when_condition=lambda row: row.fulfillment_action in ('approve_discount', 'reject_discount'),
                    as_condition=lambda row: Security.current_user_has_role('manager'), error_msg="Only a manager may approve or reject a discount", name="discount_decision_by_manager")
    approving = lambda row: row.fulfillment_action == 'approve_discount'
    Rule.formula(derive=models.Order.approved_by, as_expression=lambda row: Security.current_user_name(), when_condition=approving)
    Rule.formula(derive=models.Order.date_approved, as_expression=lambda row: datetime.datetime.now(), when_condition=approving)
    Rule.formula(derive=models.Order.discount_percent, as_expression=lambda row: models.SysConfig.current().green_discount_percent, when_condition=approving)
    Rule.constraint(validate=models.Order, as_condition=lambda row, logic_row: row.fulfillment_action == 'approve_discount' or (not row.discount_percent if logic_row.is_inserted() else not logic_row.are_attributes_changed([models.Order.discount_percent])),
                    error_msg="Order {row.id}: the discount is set only by Approve Discount", name="discount_by_approval")
    Rule.formula(derive=models.Item.discount_percent, as_expression=lambda row: row.order.discount_percent if row.green == True else Decimal(0))
    Rule.constraint(validate=models.Item, as_condition=lambda row: row.discount_percent == (row.order.discount_percent if row.green == True else 0),
                    error_msg="Item {row.id}: the discount follows its Order (set only by Approve Discount)", name="item_discount_follows_order")

    # 5. Ship: sets date_shipped; must be Paid first
    shipping = lambda row: row.fulfillment_status == 'Shipped'
    Rule.constraint(validate=models.Order, when_condition=shipping, as_condition=lambda row: row.payment_status == 'Paid', error_msg="Order {row.id} must be Paid before it ships (it is {row.payment_status})", name="paid_before_ship")
    Rule.formula(derive=models.Order.date_shipped, as_expression=lambda row: datetime.date.today(), when_condition=shipping)
    Rule.constraint(validate=models.Order, as_condition=lambda row, logic_row: row.fulfillment_action == 'ship' or (row.date_shipped is None if logic_row.is_inserted() else not logic_row.are_attributes_changed([models.Order.date_shipped])),
                    error_msg="Order {row.id}: date_shipped is set only by Ship", name="date_shipped_by_ship")

    # 7. The lock: once Submitted (any state after Started), only the actions change the Order and its Items
    Rule.constraint(validate=models.Order, as_condition=lambda row, logic_row: logic_row.is_inserted() or logic_row.old_row.fulfillment_status == 'Started' or not logic_row.are_attributes_changed([models.Order.notes, models.Order.customer_id, models.Order.CreatedOn, models.Order.item_count]),
                    error_msg="Order {row.id} is {row.fulfillment_status}: it can be changed only by its actions", name="order_locked")
    Rule.constraint(validate=models.Item, as_condition=lambda row, logic_row: row.order.fulfillment_status == 'Started' or (not logic_row.is_inserted() and not logic_row.are_attributes_changed([models.Item.quantity, models.Item.product_id, models.Item.order_id])),
                    error_msg="Item {row.id}: its Order is no longer Started, so it can be changed only by the Order's actions", name="item_locked")
