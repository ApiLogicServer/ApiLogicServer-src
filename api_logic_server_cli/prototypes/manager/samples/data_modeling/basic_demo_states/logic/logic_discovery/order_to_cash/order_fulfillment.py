"""
Order Fulfillment: an Order moves through fulfillment states, by actions (buttons on the Order form)
    1. A new Order is Started.
    2. Submit: a Started Order goes to Discount Review if it has more than 10 units of green Products, otherwise to Submitted.
       The Order must have at least one Item. Record when it was submitted.
    3. Approve Discount: a Discount Review Order goes to Submitted, and its green Items get a discount percent of 10.
       Only a manager may approve. Record who approved it (the user name) and when.
    4. Reject Discount: a Discount Review Order goes to Submitted, at full price. Only a manager may reject.
    5. Ship: a Submitted Order goes to Shipped, and sets date_shipped. It must be Paid first.
    6. Cancel: a Started, Discount Review or Submitted Order goes to Cancelled.
    7. Once Submitted, the Order and its Items cannot be changed, except by these actions.

version: 1.2
created: 2026-12-09T11:55:00
updated: 2026-12-10 (Rule.state: the moves are rows of fulfillment_transition)
created_by: claude-opus-5-5
"""

from datetime import date, datetime
from logic_bank.logic_bank import Rule
from database import models


def _current_user_name():
    """The signed-in user's name, or None when there is no request user (seed script, message, security off)."""
    try:
        from security.system.authorization import Security   # import here: logic loads before security
        user = Security.current_user()
    except Exception:
        return None
    for attribute in ('name', 'id'):            # Keycloak users: name; SQL provider users: id (the user name)
        value = getattr(user, attribute, None)
        if isinstance(value, str) and value:
            return value
    return None


def _current_user_is_manager() -> bool:
    """True only if a request user exists and holds the manager role; no user -> False."""
    try:
        from security.system.authorization import Security
        return Security.current_user_has_role('manager')
    except Exception:
        return False


def _approve_discount(row, old_row, logic_row):
    """Order event: Approve Discount records the approver and when, and sets the green discount percent (from SysConfig)."""
    row.approved_by = _current_user_name()
    row.approved_on = datetime.now()
    row.green_discount_percent = models.SysConfig.current(logic_row.session).green_discount_percent


def _record_submitted(row, old_row, logic_row):
    """Order event: records when the Order was submitted (it entered Discount Review or Submitted)."""
    row.submitted_on = datetime.now()


def _set_date_shipped(row, old_row, logic_row):
    """Order event: Ship sets date_shipped (which takes the Order out of the Customer's balance)."""
    row.date_shipped = date.today()


on_submit = lambda row: row.fulfillment_status in ('Discount Review', 'Submitted')
on_ship = lambda row: row.fulfillment_status == 'Shipped'


def declare_logic():
    """Business logic rules for Order Fulfillment."""

    # 1-6. The states and their moves are rows of fulfillment_transition (from, action, to, condition): a new Order is
    # Started; Submit is routed to Discount Review when the green condition holds, else to Submitted; and so on.
    # The buttons set Order.fulfillment_action; the state cannot be set directly (no transition has no action).
    Rule.state(column=models.Order.fulfillment_status, action="fulfillment_action", transitions=models.FulfillmentTransition,
               conditions={"green": lambda row, logic_row: row.green_quantity > models.SysConfig.current(logic_row.session).discount_review_quantity})

    # 2. Submit: needs an Item; record when
    Rule.copy(derive=models.Item.green, from_parent=models.Product.green)
    Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == 'yes')
    Rule.count(derive=models.Order.item_count, as_count_of=models.Item)
    Rule.constraint(validate=models.Order, when_condition=on_submit, as_condition=lambda row: row.item_count > 0, error_msg="An Order must have at least one Item to be submitted", name="submit_needs_item")
    Rule.early_row_event(on_class=models.Order, calling=_record_submitted, when_condition=on_submit, name="record_submitted")

    # 3, 4. Approve / Reject Discount: by a manager; approve records the approver and the discount (the action says which)
    Rule.constraint(validate=models.Order, when_condition=lambda row: row.fulfillment_action in ('approve_discount', 'reject_discount'), as_condition=lambda row: _current_user_is_manager(), error_msg="Only a manager may approve or reject a discount", name="discount_decision_by_manager")
    Rule.early_row_event(on_class=models.Order, calling=_approve_discount, when_condition=lambda row: row.fulfillment_action == 'approve_discount', name="approve_discount")
    Rule.formula(derive=models.Item.discount_percent, as_expression=lambda row: row.order.green_discount_percent if row.green == 'yes' else 0)

    # 5. Ship: must be Paid; sets date_shipped
    Rule.constraint(validate=models.Order, when_condition=on_ship, as_condition=lambda row: row.payment_status == 'Paid', error_msg="An Order must be Paid before it is Shipped (payment is {row.payment_status})", name="ship_requires_paid")
    Rule.early_row_event(on_class=models.Order, calling=_set_date_shipped, when_condition=on_ship, name="set_date_shipped")

    # 7. Locked once Submitted: the Order's own data and its Items change only while Started (the actions change other columns)
    Rule.constraint(validate=models.Order, as_condition=lambda row, logic_row: logic_row.is_inserted() or logic_row.old_row.fulfillment_status == 'Started' or not logic_row.are_attributes_changed([models.Order.notes, models.Order.customer_id, models.Order.item_count]), error_msg="Order {row.id} is {row.fulfillment_status}: it can be changed only by its actions", name="order_locked")
    Rule.constraint(validate=models.Item, as_condition=lambda row, logic_row: row.order is None or row.order.fulfillment_status == 'Started' or (not logic_row.is_inserted() and not logic_row.are_attributes_changed([models.Item.quantity, models.Item.product_id, models.Item.order_id])), error_msg="Items cannot be added or changed once the Order is submitted", name="item_locked")
