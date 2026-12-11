"""
Order Fulfillment: an Order moves through fulfillment states, by actions (buttons on the Order form)
    1. A new Order is Started.
    2. Submit: a Started Order goes to Discount Review if it has more than 10 units of green Products, otherwise to Submitted.
       The Order must have at least one Item. Record when it was submitted.
    3. Approve Discount: a Discount Review Order goes to Submitted, and its green Items get a 10% discount.
       Only a manager may approve. Record who approved it (the user name) and when.
    4. Reject Discount: a Discount Review Order goes to Submitted, at full price. Only a manager may reject.
    5. Ship: a Submitted Order goes to Shipped, and sets date_shipped. It must be Paid first.
    6. Cancel: a Started, Discount Review or Submitted Order goes to Cancelled.
    7. Once Submitted, the Order and its Items cannot be changed, except by these actions.

version: 1.0
created: 2026-12-10
created_by: claude-opus-5-5
"""
import datetime
from decimal import Decimal
from logic_bank.logic_bank import Rule
from database import models


def _current_user_is_manager() -> bool:
    """True only if a request user exists and holds the manager role; no user -> False."""
    try:
        from security.system.authorization import Security   # import here: logic loads before security
        return Security.current_user_has_role('manager')
    except Exception:
        return False        # no request / no signed-in user: not a manager, so the rule is enforced


def _current_user_name() -> str:
    """The signed-in user's name (security off, or no request: 'public')."""
    try:
        from security.system.authorization import Security
        from config.config import Config
        if not Config.SECURITY_ENABLED:
            return 'public'
        user = Security.current_user()
        name = getattr(user, 'name', None)          # Keycloak: preferred_username; SQL provider: the User row
        return name if isinstance(name, str) and name else str(user.id)
    except Exception:
        return 'public'


def _record_submit(row: models.Order, old_row: models.Order, logic_row):
    """Order event: on Submit, records when the Order was submitted (submitted_on)."""
    row.submitted_on = datetime.datetime.now()


def _approve_discount(row: models.Order, old_row: models.Order, logic_row):
    """Order event: on Approve Discount, marks the discount approved (green Items' discount_percent re-derives)
    and records who approved it, and when."""
    row.discount_approved = True
    row.approved_by = _current_user_name()
    row.approved_on = datetime.datetime.now()


def _set_date_shipped(row: models.Order, old_row: models.Order, logic_row):
    """Order event: on Ship (entering Shipped), sets date_shipped to today."""
    row.date_shipped = datetime.date.today()


def _item_discount_percent(row: models.Item, old_row: models.Item, logic_row):
    """Derive discount_percent: the SysConfig green discount for a green Item of an Order whose discount was approved, else 0."""
    approved = row.order.discount_approved if row.order is not None else False
    green = row.is_green
    if green and approved:
        return models.SysConfig.current(logic_row.session).green_discount_percent
    return Decimal(0)


def declare_logic():
    """Business logic rules for Order Fulfillment."""
    # 1, 2, 3, 4, 5, 6: the moves are rows of fulfillment_transition (initial Started; submit routed by "green")
    Rule.state(column=models.Order.fulfillment_status, action="fulfillment_action", transitions=models.FulfillmentTransition,
               conditions={"green": lambda row, logic_row: row.green_quantity > models.SysConfig.current(logic_row.session).discount_review_quantity})

    # 2: green units, at least one Item, record when submitted
    Rule.copy(derive=models.Item.is_green, from_parent=models.Product.is_green)
    Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.is_green == True)
    Rule.count(derive=models.Order.item_count, as_count_of=models.Item)
    Rule.constraint(validate=models.Order, when_condition=lambda row: row.fulfillment_action == 'submit', as_condition=lambda row: row.item_count > 0, error_msg="Order {row.id} must have at least one Item to be submitted", name="submit_needs_items")
    Rule.early_row_event(on_class=models.Order, calling=_record_submit, when_condition=lambda row: row.fulfillment_action == 'submit', name="record_submit")

    # 3, 4: only a manager approves or rejects; approve records who and when, and green Items get the discount
    Rule.constraint(validate=models.Order, when_condition=lambda row: row.fulfillment_action in ('approve_discount', 'reject_discount'), as_condition=lambda row: _current_user_is_manager(), error_msg="Only a manager may approve or reject a discount", name="discount_decision_by_manager")
    Rule.early_row_event(on_class=models.Order, calling=_approve_discount, when_condition=lambda row: row.fulfillment_action == 'approve_discount', name="approve_discount")
    Rule.formula(derive=models.Item.discount_percent, calling=_item_discount_percent)

    # 5: Ship must be Paid first, and sets date_shipped
    Rule.constraint(validate=models.Order, when_condition=lambda row: row.fulfillment_status == 'Shipped', as_condition=lambda row: row.payment_status == 'Paid', error_msg="Order {row.id} must be Paid before it is Shipped (it is {row.payment_status})", name="ship_needs_payment")
    Rule.early_row_event(on_class=models.Order, calling=_set_date_shipped, when_condition=lambda row: row.fulfillment_status == 'Shipped', name="set_date_shipped")

    # 7: the lock - user-edited columns change only while Started (actions change other columns, or run as an action)
    Rule.constraint(validate=models.Order, as_condition=lambda row, logic_row: logic_row.is_inserted() or logic_row.old_row.fulfillment_status == 'Started' or row.fulfillment_action is not None or not logic_row.are_attributes_changed([models.Order.notes, models.Order.customer_id, models.Order.item_count, models.Order.date_shipped, models.Order.discount_approved, models.Order.approved_by, models.Order.approved_on, models.Order.submitted_on]), error_msg="Order {row.id} is {row.fulfillment_status}: it can be changed only by its actions", name="order_locked")
    Rule.constraint(validate=models.Item, as_condition=lambda row, logic_row: logic_row.is_inserted() or row.order.fulfillment_status == 'Started' or not logic_row.are_attributes_changed([models.Item.quantity, models.Item.product_id]), error_msg="Item {row.id}: its Order is no longer Started, and can be changed only by its actions", name="item_locked")
