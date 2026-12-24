"""
**Process: Order to Cash**

**Order Fulfillment:**

1. A new Order is Started. Submit sends it on; it must have at least one Item.
2. An Order ready to ship (submitted, and approved if it needed approval)
   goes to the warehouse team.
3. Ship sets date_shipped.
4. An Order not yet shipped can be cancelled.

version: 1.0
created: 2026-12-23T15:20:00
created_by: claude-opus-5-5 (Claude Code)
"""

from logic_bank.logic_bank import Rule
from database import models
from security.system.authorization import Security
from timers.system.timer import now, today


OPEN = ('Queued', 'Claimed')


def _create_fulfillment_task(row: models.Order, old_row: models.Order, logic_row):
    """Order event: an Order that becomes Ready to Ship goes to the warehouse team - inserts its fulfillment task
    (a row in the team's queue); the task's own rules set who, when and the team."""
    task_logic_row = logic_row.new_logic_row(models.SysTaskOrderFulfillment)
    task_logic_row.link(to_parent=logic_row)
    task_logic_row.row.reason = f"Order {row.id} is ready to ship"
    task_logic_row.insert(reason="ready to ship")


def _request_order_ship(row: models.SysTaskOrderFulfillment, old_row: models.SysTaskOrderFulfillment, logic_row):
    """SysTaskOrderFulfillment event: the warehouse shipped the task - requests the Order's ship action, so the Order's
    own Rule.state and constraints check it (and date_shipped is set)."""
    order = row.order
    order_logic_row = logic_row.user_row_update(row=order, ins_upd_dlt="upd")
    order.order_action = 'ship'
    order_logic_row.update(reason=f"shipped on fulfillment task {row.id}")


def _withdraw_open_tasks(row: models.Order, old_row: models.Order, logic_row):
    """Order event: a cancelled Order leaves the team queues - requests withdraw on each of its open approval and
    fulfillment tasks."""
    for task in list(row.SysTaskOrderApprovalList) + list(row.SysTaskOrderFulfillmentList):
        if task.task_status in OPEN:
            task_logic_row = logic_row.user_row_update(row=task, ins_upd_dlt="upd")
            task.task_action = 'withdraw'
            task_logic_row.update(reason=f"Order {row.id} cancelled")


def declare_logic():
    """Business logic rules for Order Fulfillment (and the Order's states, which Order Approval also uses)."""

    # Rule.state derives order_status from the transition rows of SysOrderStatusTransition.
    # order_action is the button pressed ('submit', 'cancel'; 'approve', 'reject' and 'ship' come from the tasks):
    # not a column. The Order's action methods set it (or a PATCH of it), the rules below read it in the same
    # transaction, and it is cleared after.  needs_approval routes Submit (Order Approval, clause 1).
    Rule.state(column=models.Order.order_status, action="order_action", transitions=models.SysOrderStatusTransition,
               conditions={"needs_approval": lambda row: row.amount_total > models.SysConfig.current().approval_threshold})

    # 1. Submit: at least one Item
    Rule.count(derive=models.Order.item_count, as_count_of=models.Item)
    Rule.constraint(validate=models.Order, when_condition=lambda row: row.order_action == 'submit', as_condition=lambda row: row.item_count > 0, error_msg="Order {row.id} has no Items: add one before Submit", name="submit_needs_items")

    # 2. Ready to ship: to the warehouse team's queue
    Rule.row_event(on_class=models.Order, calling=_create_fulfillment_task, when_condition=lambda row: row.order_status == 'Ready to Ship', name="to_warehouse_queue")

    # 3. Ship sets date_shipped - decided on the fulfillment task, not by editing the Order
    Rule.formula(derive=models.Order.date_shipped, as_expression=lambda row: today(), when_condition=lambda row: row.order_status == 'Shipped')
    Rule.constraint(validate=models.Order, when_condition=lambda row: row.order_action == 'ship', as_condition=lambda row, logic_row: logic_row.nest_level > 0, error_msg="Order {row.id}: Ship is done on its fulfillment task, by the warehouse", name="ship_on_task")
    Rule.constraint(validate=models.Order, as_condition=lambda row, logic_row: row.order_action == 'ship' or (row.date_shipped is None if logic_row.is_inserted() else not logic_row.are_attributes_changed([models.Order.date_shipped])), error_msg="Order {row.id}: date_shipped is set only by Ship", name="date_shipped_by_ship")

    # 4. Cancel (Rule.state: only from Started, Awaiting Approval, Ready to Ship): open tasks are withdrawn
    Rule.row_event(on_class=models.Order, calling=_withdraw_open_tasks, when_condition=lambda row: row.order_status == 'Cancelled', name="withdraw_open_tasks")

    # The fulfillment task: Queued -> claim -> Claimed -> ship -> Shipped (release back to Queued; withdraw on cancel)
    Rule.state(column=models.SysTaskOrderFulfillment.task_status, action="task_action", transitions=models.SysOrderFulfillmentTransition)
    inserting = lambda row, logic_row: logic_row.is_inserted()
    Rule.formula(derive=models.SysTaskOrderFulfillment.assigned_role, as_expression=lambda row: models.SysConfig.current().fulfillment_role, when_condition=inserting)
    Rule.formula(derive=models.SysTaskOrderFulfillment.created_by, as_expression=lambda row: Security.current_user_name(), when_condition=inserting)
    Rule.formula(derive=models.SysTaskOrderFulfillment.created_on, as_expression=lambda row: now(), when_condition=inserting)
    holding = lambda row: row.task_action in ('claim', 'release')
    Rule.formula(derive=models.SysTaskOrderFulfillment.claimed_by, as_expression=lambda row: Security.current_user_name() if row.task_action == 'claim' else None, when_condition=holding)
    Rule.formula(derive=models.SysTaskOrderFulfillment.claimed_on, as_expression=lambda row: now() if row.task_action == 'claim' else None, when_condition=holding)
    shipping = lambda row: row.task_action == 'ship'
    Rule.formula(derive=models.SysTaskOrderFulfillment.decided_by, as_expression=lambda row: Security.current_user_name(), when_condition=shipping)
    Rule.formula(derive=models.SysTaskOrderFulfillment.decided_on, as_expression=lambda row: now(), when_condition=shipping)
    Rule.constraint(validate=models.SysTaskOrderFulfillment, as_condition=lambda row, logic_row: not logic_row.is_inserted() or logic_row.nest_level > 0, error_msg="A fulfillment task is created when its Order is ready to ship, not directly", name="created_by_rule")
    Rule.constraint(validate=models.SysTaskOrderFulfillment, when_condition=lambda row: row.task_action == 'claim', as_condition=lambda row: Security.current_user_has_role(row.assigned_role), error_msg="Task {row.id} is for the {row.assigned_role} team", name="claim_by_team")
    Rule.constraint(validate=models.SysTaskOrderFulfillment, when_condition=lambda row: row.task_action in ('ship', 'release'), as_condition=lambda row, logic_row: logic_row.old_row.claimed_by == Security.current_user_name(), error_msg="Task {row.id}: only the person who claimed it can act on it", name="act_by_holder")
    Rule.constraint(validate=models.SysTaskOrderFulfillment, when_condition=lambda row: row.task_action == 'withdraw', as_condition=lambda row, logic_row: logic_row.nest_level > 0, error_msg="Task {row.id} is withdrawn only by cancelling its Order", name="withdraw_on_cancel")
    Rule.constraint(validate=models.SysTaskOrderFulfillment, as_condition=lambda row, logic_row: logic_row.is_inserted() or row.task_action in ('claim', 'release') or not logic_row.are_attributes_changed([models.SysTaskOrderFulfillment.claimed_by, models.SysTaskOrderFulfillment.assigned_role]), error_msg="Task {row.id}: who holds it changes only by Claim or Release", name="holder_by_action")
    Rule.row_event(on_class=models.SysTaskOrderFulfillment, calling=_request_order_ship, when_condition=lambda row: row.task_status == 'Shipped', name="ship_order")
