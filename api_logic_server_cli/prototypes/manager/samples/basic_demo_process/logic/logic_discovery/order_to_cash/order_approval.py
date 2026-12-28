"""
**Order Approval:**

1. When an Order over 1,000 is submitted, it goes to the sales managers for approval, to respond within 2 days.
2. Approve lets it ship. Reject requires a reason, and cancels the Order.
3. If it is not decided in time, it is escalated to the sales director, with 2 more days.

version: 1.0
created: 2026-12-28T06:20:50Z
created_by: claude-opus-5-5 (Claude Code)
"""

from datetime import timedelta
from logic_bank.logic_bank import Rule
from database import models
from security.system.authorization import Security
from timers.system.timer import now, timer_context


def _request_approval(row, old_row, logic_row):
    """Order event: a submitted Order over the approval threshold goes to the sales managers, as an approval task in their queue."""
    task = logic_row.new_logic_row(models.SysTaskOrderApproval)
    task.link(to_parent=logic_row)
    task.row.reason = f"Order {row.id} for {float(row.amount_total):,.2f} is over the approval threshold"
    task.insert(reason="approval requested")


def _decide_the_order(row, old_row, logic_row):
    """SysTaskOrderApproval event: the decision (approve or reject) requests the Order's own action, so approve lets it ship and reject cancels it."""
    order_logic_row = logic_row.user_row_update(row=row.order, ins_upd_dlt="upd")
    row.order.order_action = row.task_action
    order_logic_row.update(reason=f"{row.task_action} by {row.decided_by}")


def declare_logic():
    """Business logic rules for Order Approval (the sales manager queue, with escalation to the sales director)."""

    # 1. over the threshold (Order.order_status 'needs_approval', in order_fulfillment.py) -> a task for the sales managers
    Rule.row_event(on_class=models.Order, calling=_request_approval, when_condition=lambda row: row.order_status == 'Awaiting Approval', name="request_approval")

    # Rule.state derives task_status from the transition rows of SysApprovalTaskTransition.
    # task_action is the button pressed ('claim', 'release', 'approve', 'reject'; 'escalate' from the timer, 'withdraw' from cancel): not a column.
    # The task's action methods set it (or a PATCH of it), the rules below read it in the same transaction, and it is cleared after.
    Rule.state(column=models.SysTaskOrderApproval.task_status, action="task_action", transitions=models.SysApprovalTaskTransition)

    inserting = lambda row, logic_row: logic_row.is_inserted()
    escalating = lambda row: row.task_action == 'escalate'
    routing = lambda row, logic_row: logic_row.is_inserted() or row.task_action == 'escalate'
    Rule.formula(derive=models.SysTaskOrderApproval.assigned_role, as_expression=lambda row: models.SysConfig.current().escalation_role if row.task_action == 'escalate' else models.SysConfig.current().approver_role, when_condition=routing)
    Rule.formula(derive=models.SysTaskOrderApproval.respond_by, as_expression=lambda row: now() + timedelta(days=models.SysConfig.current().escalation_respond_days if row.task_action == 'escalate' else models.SysConfig.current().approval_respond_days), when_condition=routing)
    Rule.formula(derive=models.SysTaskOrderApproval.escalated_on, as_expression=lambda row: now(), when_condition=escalating)
    Rule.formula(derive=models.SysTaskOrderApproval.created_by, as_expression=lambda row: Security.current_user_name(), when_condition=inserting)
    Rule.formula(derive=models.SysTaskOrderApproval.created_on, as_expression=lambda row: now(), when_condition=inserting)
    Rule.copy(derive=models.SysTaskOrderApproval.created_amount_total, from_parent=models.Order.amount_total)

    holding = lambda row: row.task_action in ('claim', 'release', 'escalate')
    Rule.formula(derive=models.SysTaskOrderApproval.claimed_by, as_expression=lambda row: Security.current_user_name() if row.task_action == 'claim' else None, when_condition=holding)
    Rule.formula(derive=models.SysTaskOrderApproval.claimed_on, as_expression=lambda row: now() if row.task_action == 'claim' else None, when_condition=holding)

    # 2. Approve lets it ship (Order -> Ready to Ship); Reject requires a reason, and cancels the Order
    deciding = lambda row: row.task_action in ('approve', 'reject')
    Rule.formula(derive=models.SysTaskOrderApproval.decided_by, as_expression=lambda row: Security.current_user_name(), when_condition=deciding)
    Rule.formula(derive=models.SysTaskOrderApproval.decided_on, as_expression=lambda row: now(), when_condition=deciding)
    Rule.formula(derive=models.SysTaskOrderApproval.decided_amount_total, as_expression=lambda row: row.order.amount_total, when_condition=deciding)
    Rule.required(on=models.SysTaskOrderApproval, columns=[models.SysTaskOrderApproval.decision_comment], when=lambda row: row.task_action == 'reject', error_msg="Reject requires a reason (decision_comment)", name="reject_needs_reason")
    Rule.row_event(on_class=models.SysTaskOrderApproval, calling=_decide_the_order, when_condition=deciding, name="decide_the_order")

    # Task guards (tasks_and_timers.md, section 1, "Guards: the closing check")
    Rule.constraint(validate=models.SysTaskOrderApproval, as_condition=lambda row, logic_row: not logic_row.is_inserted() or logic_row.nest_level > 0, error_msg="Approval tasks are created by the rules (an Order submitted over the threshold), not directly", name="created_by_rule")
    Rule.constraint(validate=models.SysTaskOrderApproval, when_condition=lambda row: row.task_action == 'claim', as_condition=lambda row: Security.current_user_has_role(row.assigned_role), error_msg="Task {row.id} is for the {row.assigned_role} team", name="claim_by_team")
    Rule.constraint(validate=models.SysTaskOrderApproval, when_condition=lambda row: row.task_action == 'claim', as_condition=lambda row: Security.current_user_name() not in (row.created_by, row.order.created_by), error_msg="Task {row.id}: you cannot approve your own request", name="not_own_request")
    Rule.constraint(validate=models.SysTaskOrderApproval, when_condition=lambda row: row.task_action in ('approve', 'reject', 'release'), as_condition=lambda row, logic_row: logic_row.old_row.claimed_by == Security.current_user_name(), error_msg="Task {row.id}: only the person who claimed it can {row.task_action} it", name="act_by_holder")
    Rule.constraint(validate=models.SysTaskOrderApproval, as_condition=lambda row, logic_row: logic_row.is_inserted() or row.task_action in ('claim', 'release', 'escalate') or not logic_row.are_attributes_changed([models.SysTaskOrderApproval.claimed_by, models.SysTaskOrderApproval.claimed_on, models.SysTaskOrderApproval.assigned_role, models.SysTaskOrderApproval.respond_by, models.SysTaskOrderApproval.escalated_on]), error_msg="Task {row.id}: who holds it, its team and its deadline change only by Claim, Release and the escalation timer", name="holder_by_action")
    Rule.constraint(validate=models.SysTaskOrderApproval, when_condition=lambda row: row.task_action == 'escalate', as_condition=lambda row: timer_context.get() is not None, error_msg="Task {row.id}: escalation is done by the timer, when the deadline passes", name="escalate_by_timer")
    Rule.constraint(validate=models.SysTaskOrderApproval, when_condition=lambda row: row.task_action == 'withdraw', as_condition=lambda row, logic_row: logic_row.nest_level > 0, error_msg="Task {row.id} is withdrawn only by cancelling its Order", name="withdraw_on_cancel")
    Rule.constraint(validate=models.SysTaskOrderApproval, as_condition=lambda row, logic_row: logic_row.is_inserted() or logic_row.is_updated() and not logic_row.are_attributes_changed([models.SysTaskOrderApproval.created_by, models.SysTaskOrderApproval.created_on, models.SysTaskOrderApproval.reason, models.SysTaskOrderApproval.order_id, models.SysTaskOrderApproval.created_amount_total]), error_msg="Task {row.id}: its record (who asked, for what) is kept: it cannot be changed or deleted", name="request_record_kept")
    Rule.constraint(validate=models.SysTaskOrderApproval, as_condition=lambda row, logic_row: logic_row.is_inserted() or row.task_action in ('approve', 'reject') or not logic_row.are_attributes_changed([models.SysTaskOrderApproval.decided_by, models.SysTaskOrderApproval.decided_on, models.SysTaskOrderApproval.decided_amount_total]), error_msg="Task {row.id}: the decision (who, when, what) is set only by Approve or Reject", name="decision_by_action")
    Rule.constraint(validate=models.SysTaskOrderApproval, as_condition=lambda row, logic_row: logic_row.is_inserted() or not logic_row.are_attributes_changed([models.SysTaskOrderApproval.decision_comment]) or logic_row.old_row.task_status == 'Claimed' and logic_row.old_row.claimed_by == Security.current_user_name(), error_msg="Task {row.id}: only the person holding it can write its comment", name="comment_by_holder")
