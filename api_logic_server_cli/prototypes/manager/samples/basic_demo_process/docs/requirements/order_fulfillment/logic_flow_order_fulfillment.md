# Logic Flow — basic_demo_process [order_fulfillment]

> Scoped to requirement: **order_fulfillment**

<table>
<tr valign="top">
<td width="65%">

![logic flow](logic_diagrams/logic_diagram_order_fulfillment.svg)

</td>
<td width="35%">

### Rules

1. `created_amount_total = copy(amount_total)`<br>
2. `created_by = Security.current_user_name() set on is_inserted()`<br>
3. `date_shipped = today() set on order_status == 'Shipped'`<br>
4. `assigned_role = models.SysConfig.current().fulfillment_role set on is_inserted()`<br>
5. `created_by = Security.current_user_name() set on is_inserted()`<br>
6. `created_on = now() set on is_inserted()`<br>
7. `claimed_by = Security.current_user_name() if task_action == 'claim' else None set on task_action in ('claim', 'release')`<br>
8. `claimed_on = now() if task_action == 'claim' else None set on task_action in ('claim', 'release')`<br>
9. `decided_by = Security.current_user_name() set on task_action == 'ship'`<br>
10. `decided_on = now() set on task_action == 'ship'`<br>
11. `order_status = state(order_action, SysOrderTransition) [needs_approval]`<br>
12. `task_status = state(task_action, SysFulfillmentTaskTransition)`<br>
13. `item_count = count(Item)`<br>
14. constraint: `Order`<br>
15. constraint: `Item`<br>
16. constraint: `SysTaskOrderFulfillment`<br>
17. `Order` → `_send_to_warehouse` (row_event) — Order event: an Order that becomes Ready to Ship goes to the warehouse team, as a fulfillment task in their queue.<br>
18. `Order` → `_withdraw_open_tasks` (row_event) — Order event: cancelling an Order withdraws its open (Queued or Claimed) approval and fulfillment tasks.<br>
19. `SysTaskOrderFulfillment` → `_ship_the_order` (row_event) — SysTaskOrderFulfillment event: the warehouse's Ship requests the Order's own ship action (Rule.state checks it).

</td>
</tr>
</table>

## Requirements

```
**Order Fulfillment:**

1. A new Order is Started. Submit sends it on; it must have at least one Item.
2. An Order ready to ship (submitted, and approved if it needed approval) goes to the warehouse team.
3. Ship sets date_shipped.
4. An Order not yet shipped can be cancelled.

version: 1.0
created: 2026-12-28T06:20:50Z
created_by: claude-opus-5-5 (Claude Code)
```

---
_Generated 2026-12-27 22:51_
