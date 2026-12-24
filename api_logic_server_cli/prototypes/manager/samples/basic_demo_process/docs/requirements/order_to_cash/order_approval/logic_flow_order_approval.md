# Logic Flow — basic_demo_process [order_approval]

> Scoped to requirement: **order_approval**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_order_approval.svg)

</td>
<td width="35%">

### Rules

1. `created_amount_total = copy(amount_total)`<br>
2. `assigned_role = models.SysConfig.current().escalation_role if task_action == 'escalate' else models.SysConfig.current().approval_role set on is_inserted() or task_action == 'escalate'`<br>
3. `respond_by = now() + datetime.timedelta(days=models.SysConfig.current().escalation_respond_days if task_action == 'escalate' else models.SysConfig.current().approval_respond_days) set on is_inserted() or task_action == 'escalate'`<br>
4. `escalated_on = now() set on task_action == 'escalate'`<br>
5. `created_by = Security.current_user_name() set on is_inserted()`<br>
6. `created_on = now() set on is_inserted()`<br>
7. `claimed_by = Security.current_user_name() if task_action == 'claim' else None set on task_action in ('claim', 'release', 'escalate')`<br>
8. `claimed_on = now() if task_action == 'claim' else None set on task_action in ('claim', 'release', 'escalate')`<br>
9. `decided_by = Security.current_user_name() set on task_action in DECISIONS`<br>
10. `decided_on = now() set on task_action in DECISIONS`<br>
11. `decided_amount_total = Decimal(str(order.amount_total or 0)) set on task_action in DECISIONS`<br>
12. `task_status = state(task_action, SysOrderApprovalTransition)`<br>
13. constraint: `Order`<br>
14. constraint: `SysTaskOrderApproval`<br>
15. `Order` → `_create_approval_task` (row_event) — Order event: an Order submitted over the approval threshold (routed to Awaiting Approval) goes to the sales<br>
16. `SysTaskOrderApproval` → `_request_order_decision` (row_event) — SysTaskOrderApproval event: the approver decided - requests the Order's approve or reject action, so the

</td>
</tr>
</table>

## Requirements

```
**Process: Order to Cash**

**Order Approval:**

1. When an Order over 1,000 is submitted, it goes to the sales managers for approval,
   to respond within 2 days.
2. Approve lets it ship. Reject requires a reason, and cancels the Order.
3. If it is not decided in time, it is escalated to the sales director, with 2 more days.

version: 1.0
created: 2026-12-23T15:20:00
created_by: claude-opus-5-5 (Claude Code)
```

---
_Generated 2026-12-23 15:08_
