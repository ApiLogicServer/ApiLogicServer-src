# Logic Flow — basic_demo_process [order_fulfillment]

> Scoped to requirement: **order_fulfillment**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_order_fulfillment.svg)

</td>
<td width="35%">

### Rules

1. `date_shipped = today() set on order_status == 'Shipped'`<br>
2. `assigned_role = models.SysConfig.current().fulfillment_role set on is_inserted()`<br>
3. `created_by = Security.current_user_name() set on is_inserted()`<br>
4. `created_on = now() set on is_inserted()`<br>
5. `claimed_by = Security.current_user_name() if task_action == 'claim' else None set on task_action in ('claim', 'release')`<br>
6. `claimed_on = now() if task_action == 'claim' else None set on task_action in ('claim', 'release')`<br>
7. `decided_by = Security.current_user_name() set on task_action == 'ship'`<br>
8. `decided_on = now() set on task_action == 'ship'`<br>
9. `order_status = state(order_action, SysOrderStatusTransition) [needs_approval]`<br>
10. `task_status = state(task_action, SysOrderFulfillmentTransition)`<br>
11. `item_count = count(Item)`<br>
12. constraint: `Order`<br>
13. constraint: `SysTaskOrderFulfillment`<br>
14. `Order` → `_create_fulfillment_task` (row_event) — Order event: an Order that becomes Ready to Ship goes to the warehouse team - inserts its fulfillment task<br>
15. `Order` → `_withdraw_open_tasks` (row_event) — Order event: a cancelled Order leaves the team queues - requests withdraw on each of its open approval and<br>
16. `SysTaskOrderFulfillment` → `_request_order_ship` (row_event) — SysTaskOrderFulfillment event: the warehouse shipped the task - requests the Order's ship action, so the Order's

</td>
</tr>
</table>

## Requirements

```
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
```

---
_Generated 2026-12-23 15:08_
