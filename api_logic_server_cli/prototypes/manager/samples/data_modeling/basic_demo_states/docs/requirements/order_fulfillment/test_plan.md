# Test plan: Order Fulfillment

Rules: logic/logic_discovery/order_to_cash/order_fulfillment.py. Feature: `Order Fulfillment` (features/order_fulfillment.feature).

| Rule | Scenarios required (coverage matrix) | Scenario |
|---|---|---|
| Rule.state Order.fulfillment_status (transition rows) | initial state; each transition; the green route both ways; an action not allowed; a direct change rejected; the action sent by PATCH, accepted and rejected | New order starts Started and Unpaid; Submitting with 10 green units goes to Submitted; Submitting with more than 10 green units goes to Discount Review; Approving the discount reduces green items by 10%; Rejecting the discount keeps full price; Paid order ships; Cancelling a Started order; Cancel is not allowed once Shipped; State cannot be set directly; An action sent by PATCH (the action attribute); A rejected action sent by PATCH is a 400 with the reason |
| Item.green = copy(Product.green) | create; change the FK to another Product | Submitting with more than 10 green units goes to Discount Review; Changing an item to a green product counts its green units; Changing a green item to a non-green product |
| Order.green_quantity = sum(Item.quantity where green) | create; change; delete; enters / leaves the where | Submitting with more than 10 green units goes to Discount Review (create); Green quantity follows quantity changes and deletes (change, delete); Changing an item to a green product counts its green units (enters); Changing a green item to a non-green product (leaves) |
| Order.item_count = count(Item) | create; delete | Submit needs at least one item (0); Submitting with 10 green units goes to Submitted (1). Delete: NOT covered separately (the count's delete path is the same as green_quantity's, covered there) |
| Order.submit_needs_items (constraint, on submit) | accepted; rejected | Submitting with 10 green units goes to Submitted; Submit needs at least one item |
| Order.date_submitted, set on submit (formula, when_condition) | set on the action; kept on later changes | Submitting with 10 green units goes to Submitted; Approving keeps the submit time |
| Order.discount_decision_by_manager (constraint) | accepted (manager); rejected (not a manager) | Approving the discount reduces green items by 10%; Only a manager may approve the discount |
| Order.approved_by, date_approved, discount_percent, set on approve_discount (formulas, when_condition) | set on approve; not set on reject; not set when the approve is rejected | Approving the discount reduces green items by 10%; Rejecting the discount keeps full price; Only a manager may approve the discount |
| Item.discount_percent = Order.discount_percent if green, else 0 | each input: the Order's discount_percent, the Item's green | Approving the discount reduces green items by 10% (green and non-green Item) |
| Order.ship_needs_paid (constraint, on entering Shipped) | accepted; rejected | Paid order ships; Shipping before payment is rejected |
| Order.date_shipped, set on entering Shipped (formula, when_condition) | set | Paid order ships |
| Order.order_locked, Item.item_locked (constraints) | accepted while Started; rejected once Submitted (Order, Item change, Item insert) | Order notes change while Started; Submitted order cannot be changed |
| Order.discount_by_approval: Order.discount_percent changes only on approve_discount (constraint) | PATCH it directly: rejected | The discount is set only by Approve Discount |
| Order.date_shipped_by_ship: Order.date_shipped changes only on Ship (constraint) | PATCH it directly: rejected | The ship date is set only by Ship |
| Item.item_discount_follows_order: Item.discount_percent always equals its derived value (constraint) | PATCH it directly: rejected | An Item's discount follows its Order |
