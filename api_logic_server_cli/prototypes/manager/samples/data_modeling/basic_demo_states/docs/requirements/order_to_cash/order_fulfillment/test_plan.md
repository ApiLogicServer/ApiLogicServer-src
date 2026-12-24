# Test plan: Order Fulfillment

Written before the tests (testing.md Step 2b): one row per rule. Users: u2 (manager), admin (not a manager).

| Rule | Matrix cases | Scenario |
|---|---|---|
| `Order.fulfillment_status` (Rule.state) | new Order Started; submit routes to Submitted / Discount Review; approve; reject; ship; cancel; action not allowed from the state; state set directly || New Order is Started; Submit without green goes to Submitted; Submit with over 10 green goes to Discount Review; Exactly 10 green units go to Submitted; Manager approves the discount; Manager rejects the discount at full price; Ship after payment sets date_shipped; Cancel a Started Order; Ship from Started is not allowed; Setting the state directly is rejected |
| `Order.green_quantity` (sum, where green) | create (enters); non-green not counted; change quantity; delete; move (product changed to non-green: leaves) || Green quantity counts green Items only (create, not counted, change, delete); Green quantity follows a Product change (leaves) |
| `Item.green` (copy) | create; change the Product || Green quantity counts green Items only; Green quantity follows a Product change |
| `Order.item_count` (count) | create; delete (feeds the Submit check) || Item count follows inserts and deletes |
| `Order.item_required_to_submit` (transition constraint) | accepted (one Item); rejected (no Items) || Submit without green goes to Submitted; Submit without Items is rejected |
| `Order.date_submitted` (formula, set on submit) | set on submit || Submit without green goes to Submitted |
| `Order.discount_decision_by_manager` (transition constraint) | manager approves; non-manager approve rejected; non-manager reject rejected || Manager approves the discount; Non-manager approval is rejected; Non-manager rejection is rejected |
| `Order.approved_by`, `Order.date_approved` (formulas, set on approve) | set on approve; not set on reject || Manager approves the discount; Manager rejects the discount at full price |
| `Order.discount_percent` (formula, set on approve) | set on approve; 0 on reject || Manager approves the discount; Manager rejects the discount at full price |
| `Order.discount_by_approval` (constraint) | direct change rejected || Order discount set directly is rejected |
| `Item.discount_percent` (formula) | green Item gets the Order's discount; non-green stays 0 || Manager approves the discount (green Item 10, other Item 0); Item discount set directly is ignored |
| `Order.paid_before_ship` (transition constraint) | accepted (Paid); rejected (not Paid) || Ship after payment sets date_shipped; Ship before payment is rejected |
| `Order.date_shipped` (formula, set on ship) | set on ship || Ship after payment sets date_shipped |
| `Order.date_shipped_by_ship` (constraint) | direct change rejected || date_shipped set directly is rejected |
| `Order.order_locked` (constraint) | change while Started accepted; change after Submit rejected; delete while Started accepted; delete after Submit rejected || Notes change while Started is accepted; Notes change after Submit is rejected; Deleting a Started Order reduces the balance; Deleting a Submitted Order is rejected; Adding an Item after Submit is rejected (the Order's lock rejects it first, as its item_count changes) |
| `Item.item_locked` (constraint) | change quantity after Submit rejected; add an Item after Submit rejected || Item quantity after Submit is rejected; Adding an Item after Submit is rejected (rejected, by order_locked first) |

**Close-out (Step 4d):** every row names its scenarios. NOT covered: none.
