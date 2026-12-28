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
2. `assigned_role = models.SysConfig.current().escalation_role if task_action == 'escalate' else models.SysConfig.current().approver_role set on is_inserted() or task_action == 'escalate'`<br>
3. `respond_by = now() + timedelta(days=models.SysConfig.current().escalation_respond_days if task_action == 'escalate' else models.SysConfig.current().approval_respond_days) set on is_inserted() or task_action == 'escalate'`<br>
4. `escalated_on = now() set on task_action == 'escalate'`<br>
5. `created_by = Security.current_user_name() set on is_inserted()`<br>
6. `created_on = now() set on is_inserted()`<br>
7. `claimed_by = Security.current_user_name() if task_action == 'claim' else None set on task_action in ('claim', 'release', 'escalate')`<br>
8. `claimed_on = now() if task_action == 'claim' else None set on task_action in ('claim', 'release', 'escalate')`<br>
9. `decided_by = Security.current_user_name() set on task_action in ('approve', 'reject')`<br>
10. `decided_on = now() set on task_action in ('approve', 'reject')`<br>
11. `decided_amount_total = order.amount_total set on task_action in ('approve', 'reject')`<br>
12. `task_status = state(task_action, SysApprovalTaskTransition)`<br>
13. constraint: `SysTaskOrderApproval`<br>
14. `Order` → `_request_approval` (row_event) — Order event: a submitted Order over the approval threshold goes to the sales managers, as an approval task in their queue.<br>
15. `SysTaskOrderApproval` → `_decide_the_order` (row_event) — SysTaskOrderApproval event: the decision (approve or reject) requests the Order's own action, so approve lets it ship and reject cancels it.

</td>
</tr>
</table>

## Requirements

```
**Order Approval:**

1. When an Order over 1,000 is submitted, it goes to the sales managers for approval, to respond within 2 days.
2. Approve lets it ship. Reject requires a reason, and cancels the Order.
3. If it is not decided in time, it is escalated to the sales director, with 2 more days.

version: 1.0
created: 2026-12-28T06:20:50Z
created_by: claude-opus-5-5 (Claude Code)
```

---
_Generated 2026-12-27 22:51_
