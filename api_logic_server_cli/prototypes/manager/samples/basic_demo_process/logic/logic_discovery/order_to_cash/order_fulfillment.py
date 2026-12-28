"""
**Order Fulfillment:**

1. A new Order is Started. Submit sends it on; it must have at least one Item.
2. An Order ready to ship (submitted, and approved if it needed approval) goes to the warehouse team.
3. Ship sets date_shipped.
4. An Order not yet shipped can be cancelled.

version: 1.0
created: 2026-12-28T06:20:50Z
created_by: claude-opus-5-5 (Claude Code)
"""

from logic_bank.logic_bank import Rule
from database import models
from security.system.authorization import Security
from timers.system.timer import now, today


def _send_to_warehouse(row, old_row, logic_row):
    """Order event: an Order that becomes Ready to Ship goes to the warehouse team, as a fulfillment task in their queue."""
    task = logic_row.new_logic_row(models.SysTaskOrderFulfillment)
    task.link(to_parent=logic_row)
    task.row.reason = f"Order {row.id} is ready to ship"
    task.insert(reason="ready to ship")


def _withdraw_open_tasks(row, old_row, logic_row):
    """Order event: cancelling an Order withdraws its open (Queued or Claimed) approval and fulfillment tasks."""
    for each_task in list(row.SysTaskOrderApprovalList) + list(row.SysTaskOrderFulfillmentList):
        if each_task.task_status in ('Queued', 'Claimed'):
            task_logic_row = logic_row.user_row_update(row=each_task, ins_upd_dlt="upd")
            each_task.task_action = 'withdraw'
            task_logic_row.update(reason="Order cancelled")


def _ship_the_order(row, old_row, logic_row):
    """SysTaskOrderFulfillment event: the warehouse's Ship requests the Order's own ship action (Rule.state checks it)."""
    order_logic_row = logic_row.user_row_update(row=row.order, ins_upd_dlt="upd")
    row.order.order_action = 'ship'
    order_logic_row.update(reason="shipped by the warehouse")


def declare_logic():
    """Business logic rules for Order Fulfillment (the Order's states, and the warehouse queue)."""

    # Rule.state derives order_status from the transition rows of SysOrderTransition.
    # order_action is the button pressed ('submit', 'cancel'; 'approve', 'reject', 'ship' come from the tasks): not a column.
    # The Order's action methods set it (or a PATCH of it), the rules below read it in the same transaction, and it is cleared after.
    # needs_approval routes Submit to the approval queue (Order Approval, 1).
    Rule.state(column=models.Order.order_status, action="order_action", transitions=models.SysOrderTransition,
               conditions={"needs_approval": lambda row: row.amount_total > models.SysConfig.current().approval_threshold})

    # 1. Submit ... it must have at least one Item
    Rule.count(derive=models.Order.item_count, as_count_of=models.Item)
    Rule.constraint(validate=models.Order, as_condition=lambda row: row.order_status in ('Started', 'Cancelled') or row.item_count > 0, error_msg="Order {row.id} needs at least one Item to be submitted", name="at_least_one_item", collect=True)

    # guard 8 (tasks_and_timers.md): what was submitted cannot change afterwards - its customer, its items, its total
    Rule.constraint(validate=models.Order, as_condition=lambda row, logic_row: logic_row.is_inserted() or (row if logic_row.is_deleted() else logic_row.old_row).order_status == 'Started' or logic_row.is_updated() and not logic_row.are_attributes_changed([models.Order.customer_id, models.Order.amount_total, models.Order.item_count]), error_msg="Order {row.id} is {row.order_status}: what was submitted (customer, items, total) cannot change", name="locked_after_submit")

    # guard 8, for the Items: the total alone would let 3 Gadgets become 5 Widgets (450 either way)
    Rule.constraint(validate=models.Item, as_condition=lambda row, logic_row: logic_row.is_inserted() or row.order.order_status == 'Started' or not logic_row.are_attributes_changed([models.Item.product_id, models.Item.quantity, models.Item.order_id]), error_msg="Order {row.order_id} is {row.order.order_status}: its Items cannot change", name="items_locked_after_submit")

    # who placed the Order (guard 9 reads it: you cannot approve an Order you placed, whoever submitted it)
    Rule.formula(derive=models.Order.created_by, as_expression=lambda row: Security.current_user_name(), when_condition=lambda row, logic_row: logic_row.is_inserted())
    Rule.constraint(validate=models.Order, as_condition=lambda row, logic_row: logic_row.is_inserted() or not logic_row.are_attributes_changed([models.Order.created_by]), error_msg="Order {row.id}: who placed it cannot change", name="created_by_kept")

    # guard 7: approve, reject and ship are decided on the tasks, not by a PATCH of the Order
    Rule.constraint(validate=models.Order, when_condition=lambda row: row.order_action in ('approve', 'reject', 'ship'), as_condition=lambda row, logic_row: logic_row.nest_level > 0, error_msg="Order {row.id}: {row.order_action} is done on its task, not on the Order", name="decided_on_task")

    # 2. An Order ready to ship goes to the warehouse team
    Rule.row_event(on_class=models.Order, calling=_send_to_warehouse, when_condition=lambda row: row.order_status == 'Ready to Ship', name="send_to_warehouse")

    # 3. Ship sets date_shipped (and only Ship does)
    Rule.formula(derive=models.Order.date_shipped, as_expression=lambda row: today(), when_condition=lambda row: row.order_status == 'Shipped')
    Rule.constraint(validate=models.Order, as_condition=lambda row, logic_row: row.order_action == 'ship' or (not row.date_shipped if logic_row.is_inserted() else not logic_row.are_attributes_changed([models.Order.date_shipped])), error_msg="Order {row.id}: date_shipped is set only by Ship", name="date_shipped_by_ship")

    # 4. An Order not yet shipped can be cancelled (the transitions); cancelling withdraws its open tasks
    Rule.row_event(on_class=models.Order, calling=_withdraw_open_tasks, when_condition=lambda row: row.order_action == 'cancel', name="withdraw_open_tasks")

    # The warehouse queue: a fulfillment task per Order ready to ship.
    # Rule.state derives task_status from SysFulfillmentTaskTransition; task_action is the button ('claim', 'release', 'ship'; 'withdraw' from cancel).
    Rule.state(column=models.SysTaskOrderFulfillment.task_status, action="task_action", transitions=models.SysFulfillmentTaskTransition)
    inserting = lambda row, logic_row: logic_row.is_inserted()
    Rule.formula(derive=models.SysTaskOrderFulfillment.assigned_role, as_expression=lambda row: models.SysConfig.current().fulfillment_role, when_condition=inserting)
    Rule.formula(derive=models.SysTaskOrderFulfillment.created_by, as_expression=lambda row: Security.current_user_name(), when_condition=inserting)
    Rule.formula(derive=models.SysTaskOrderFulfillment.created_on, as_expression=lambda row: now(), when_condition=inserting)
    Rule.copy(derive=models.SysTaskOrderFulfillment.created_amount_total, from_parent=models.Order.amount_total)
    holding = lambda row: row.task_action in ('claim', 'release')
    Rule.formula(derive=models.SysTaskOrderFulfillment.claimed_by, as_expression=lambda row: Security.current_user_name() if row.task_action == 'claim' else None, when_condition=holding)
    Rule.formula(derive=models.SysTaskOrderFulfillment.claimed_on, as_expression=lambda row: now() if row.task_action == 'claim' else None, when_condition=holding)
    shipping = lambda row: row.task_action == 'ship'
    Rule.formula(derive=models.SysTaskOrderFulfillment.decided_by, as_expression=lambda row: Security.current_user_name(), when_condition=shipping)
    Rule.formula(derive=models.SysTaskOrderFulfillment.decided_on, as_expression=lambda row: now(), when_condition=shipping)
    Rule.row_event(on_class=models.SysTaskOrderFulfillment, calling=_ship_the_order, when_condition=shipping, name="ship_the_order")

    # Task guards (tasks_and_timers.md, section 1): #1-4, 6, 10 (#5 and #9 do not apply: no escalation, a work task)
    Rule.constraint(validate=models.SysTaskOrderFulfillment, as_condition=lambda row, logic_row: not logic_row.is_inserted() or logic_row.nest_level > 0, error_msg="Fulfillment tasks are created by the rules (an Order ready to ship), not directly", name="created_by_rule")
    Rule.constraint(validate=models.SysTaskOrderFulfillment, when_condition=lambda row: row.task_action == 'claim', as_condition=lambda row: Security.current_user_has_role(row.assigned_role), error_msg="Task {row.id} is for the {row.assigned_role} team", name="claim_by_team")
    Rule.constraint(validate=models.SysTaskOrderFulfillment, when_condition=lambda row: row.task_action in ('ship', 'release'), as_condition=lambda row, logic_row: logic_row.old_row.claimed_by == Security.current_user_name(), error_msg="Task {row.id}: only the person who claimed it can {row.task_action} it", name="act_by_holder")
    Rule.constraint(validate=models.SysTaskOrderFulfillment, as_condition=lambda row, logic_row: logic_row.is_inserted() or row.task_action in ('claim', 'release') or not logic_row.are_attributes_changed([models.SysTaskOrderFulfillment.claimed_by, models.SysTaskOrderFulfillment.claimed_on, models.SysTaskOrderFulfillment.assigned_role]), error_msg="Task {row.id}: who holds it and its team change only by Claim and Release", name="holder_by_action")
    Rule.constraint(validate=models.SysTaskOrderFulfillment, when_condition=lambda row: row.task_action == 'withdraw', as_condition=lambda row, logic_row: logic_row.nest_level > 0, error_msg="Task {row.id} is withdrawn only by cancelling its Order", name="withdraw_on_cancel")
    Rule.constraint(validate=models.SysTaskOrderFulfillment, as_condition=lambda row, logic_row: logic_row.is_inserted() or logic_row.is_updated() and not logic_row.are_attributes_changed([models.SysTaskOrderFulfillment.created_by, models.SysTaskOrderFulfillment.created_on, models.SysTaskOrderFulfillment.reason, models.SysTaskOrderFulfillment.order_id, models.SysTaskOrderFulfillment.created_amount_total]), error_msg="Task {row.id}: its record (who asked, for what) is kept: it cannot be changed or deleted", name="request_record_kept")
    Rule.constraint(validate=models.SysTaskOrderFulfillment, as_condition=lambda row, logic_row: logic_row.is_inserted() or row.task_action == 'ship' or not logic_row.are_attributes_changed([models.SysTaskOrderFulfillment.decided_by, models.SysTaskOrderFulfillment.decided_on]), error_msg="Task {row.id}: who shipped it, and when, is set only by Ship", name="decision_by_action")
    Rule.constraint(validate=models.SysTaskOrderFulfillment, as_condition=lambda row, logic_row: logic_row.is_inserted() or not logic_row.are_attributes_changed([models.SysTaskOrderFulfillment.decision_comment]) or logic_row.old_row.task_status == 'Claimed' and logic_row.old_row.claimed_by == Security.current_user_name(), error_msg="Task {row.id}: only the person holding it can write its comment", name="comment_by_holder")
