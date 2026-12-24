"""
**Process: Order to Cash**

**Order Approval:**

1. When an Order over 1,000 is submitted, it goes to the sales managers for approval,
   to respond within 2 days.
2. Approve lets it ship. Reject requires a reason, and cancels the Order.
3. If it is not decided in time, it is escalated to the sales director, with 2 more days.

version: 1.0
created: 2026-12-23T15:20:00
created_by: claude-opus-5-5 (Claude Code)
"""

import datetime
from decimal import Decimal
from logic_bank.logic_bank import Rule
from database import models
from security.system.authorization import Security
from timers.system.timer import now, timer_context


DECISIONS = ('approve', 'reject')


def _create_approval_task(row: models.Order, old_row: models.Order, logic_row):
    """Order event: an Order submitted over the approval threshold (routed to Awaiting Approval) goes to the sales
    managers - inserts its approval task (a row in their queue); the task's own rules set the team, Respond By, who
    and when, and the amount snapshot."""
    task_logic_row = logic_row.new_logic_row(models.SysTaskOrderApproval)
    task_logic_row.link(to_parent=logic_row)
    task_logic_row.row.reason = f"Order {row.id} for {row.amount_total:,.2f} is over the approval threshold"
    task_logic_row.insert(reason="needs approval")


def _request_order_decision(row: models.SysTaskOrderApproval, old_row: models.SysTaskOrderApproval, logic_row):
    """SysTaskOrderApproval event: the approver decided - requests the Order's approve or reject action, so the
    Order's own Rule.state changes it (Ready to Ship, or Cancelled)."""
    order = row.order
    order_logic_row = logic_row.user_row_update(row=order, ins_upd_dlt="upd")
    order.order_action = 'approve' if row.task_status == 'Approved' else 'reject'
    order_logic_row.update(reason=f"{row.task_status.lower()} on approval task {row.id}")


def declare_logic():
    """Business logic rules for Order Approval."""

    # 1. Over the threshold: Submit routes the Order to Awaiting Approval (the needs_approval condition, on the
    #    Order's Rule.state in order_fulfillment.py), and it goes to the sales managers' queue
    Rule.row_event(on_class=models.Order, calling=_create_approval_task, when_condition=lambda row: row.order_status == 'Awaiting Approval', name="to_approval_queue")

    # 2. Approve / Reject are decided on the task; the task requests the Order's action
    Rule.constraint(validate=models.Order, when_condition=lambda row: row.order_action in DECISIONS, as_condition=lambda row, logic_row: logic_row.nest_level > 0, error_msg="Order {row.id}: Approve and Reject are done on its approval task, by a sales manager", name="decided_on_task")
    Rule.row_event(on_class=models.SysTaskOrderApproval, calling=_request_order_decision, when_condition=lambda row: row.task_status in ('Approved', 'Rejected'), name="decide_order")

    # The approval task: Queued -> claim -> Claimed -> approve / reject (release back to Queued; escalate; withdraw)
    # Rule.state derives task_status from SysOrderApprovalTransition; task_action is the button pressed (not a column).
    Rule.state(column=models.SysTaskOrderApproval.task_status, action="task_action", transitions=models.SysOrderApprovalTransition)
    inserting = lambda row, logic_row: logic_row.is_inserted()
    escalating = lambda row: row.task_action == 'escalate'
    queued_or_escalated = lambda row, logic_row: logic_row.is_inserted() or row.task_action == 'escalate'
    Rule.formula(derive=models.SysTaskOrderApproval.assigned_role, as_expression=lambda row: models.SysConfig.current().escalation_role if row.task_action == 'escalate' else models.SysConfig.current().approval_role, when_condition=queued_or_escalated)
    Rule.formula(derive=models.SysTaskOrderApproval.respond_by, as_expression=lambda row: now() + datetime.timedelta(days=models.SysConfig.current().escalation_respond_days if row.task_action == 'escalate' else models.SysConfig.current().approval_respond_days), when_condition=queued_or_escalated)
    Rule.formula(derive=models.SysTaskOrderApproval.escalated_on, as_expression=lambda row: now(), when_condition=escalating)
    Rule.formula(derive=models.SysTaskOrderApproval.created_by, as_expression=lambda row: Security.current_user_name(), when_condition=inserting)
    Rule.formula(derive=models.SysTaskOrderApproval.created_on, as_expression=lambda row: now(), when_condition=inserting)
    Rule.copy(derive=models.SysTaskOrderApproval.created_amount_total, from_parent=models.Order.amount_total)
    holding = lambda row: row.task_action in ('claim', 'release', 'escalate')
    Rule.formula(derive=models.SysTaskOrderApproval.claimed_by, as_expression=lambda row: Security.current_user_name() if row.task_action == 'claim' else None, when_condition=holding)
    Rule.formula(derive=models.SysTaskOrderApproval.claimed_on, as_expression=lambda row: now() if row.task_action == 'claim' else None, when_condition=holding)
    deciding = lambda row: row.task_action in DECISIONS
    Rule.formula(derive=models.SysTaskOrderApproval.decided_by, as_expression=lambda row: Security.current_user_name(), when_condition=deciding)
    Rule.formula(derive=models.SysTaskOrderApproval.decided_on, as_expression=lambda row: now(), when_condition=deciding)
    Rule.formula(derive=models.SysTaskOrderApproval.decided_amount_total, as_expression=lambda row: Decimal(str(row.order.amount_total or 0)), when_condition=deciding)
    Rule.required(on=models.SysTaskOrderApproval, columns=[models.SysTaskOrderApproval.decision_comment], when=lambda row: row.task_action == 'reject', error_msg="Reject requires a reason: enter the Decision Comment first", name="reject_needs_reason")
    Rule.constraint(validate=models.SysTaskOrderApproval, as_condition=lambda row, logic_row: not logic_row.is_inserted() or logic_row.nest_level > 0, error_msg="An approval task is created when its Order is submitted, not directly", name="created_by_rule")
    Rule.constraint(validate=models.SysTaskOrderApproval, when_condition=lambda row: row.task_action == 'claim', as_condition=lambda row: Security.current_user_has_role(row.assigned_role), error_msg="Task {row.id} is for the {row.assigned_role} team", name="claim_by_team")
    Rule.constraint(validate=models.SysTaskOrderApproval, when_condition=lambda row: row.task_action in ('approve', 'reject', 'release'), as_condition=lambda row, logic_row: logic_row.old_row.claimed_by == Security.current_user_name(), error_msg="Task {row.id}: only the person who claimed it can act on it", name="act_by_holder")

    # 3. Not decided in time: the timer (timers/order_to_cash/approval_escalation.py) requests escalate
    Rule.constraint(validate=models.SysTaskOrderApproval, when_condition=escalating, as_condition=lambda row: timer_context.get() is not None, error_msg="Task {row.id}: escalation is done by the timer, when Respond By passes", name="escalate_by_timer")
    Rule.constraint(validate=models.SysTaskOrderApproval, when_condition=lambda row: row.task_action == 'withdraw', as_condition=lambda row, logic_row: logic_row.nest_level > 0, error_msg="Task {row.id} is withdrawn only by cancelling its Order", name="withdraw_on_cancel")
    Rule.constraint(validate=models.SysTaskOrderApproval, as_condition=lambda row, logic_row: logic_row.is_inserted() or row.task_action in ('claim', 'release', 'escalate') or not logic_row.are_attributes_changed([models.SysTaskOrderApproval.claimed_by, models.SysTaskOrderApproval.assigned_role, models.SysTaskOrderApproval.respond_by]), error_msg="Task {row.id}: who holds it and Respond By change only by its actions", name="holder_by_action")
