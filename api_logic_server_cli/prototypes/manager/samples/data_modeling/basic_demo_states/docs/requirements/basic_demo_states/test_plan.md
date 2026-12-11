# Test Plan: basic_demo_states

One row per rule, with the scenarios the coverage matrix requires. Written before the tests; the Scenario column is the close-out.
Features: `test/api_logic_server_behave/features/{check_credit, order_fulfillment, order_payment, app_integration}.feature`.

## Check Credit (`place_order/check_credit.py`)

| Rule | Planned scenarios | Scenario |
|---|---|---|
| Customer.credit_limit_check | accepted; boundary (balance = limit); rejected | Order within credit is accepted; Balance exactly at the credit limit is accepted; Order over credit is rejected |
| Customer.balance (sum, where unshipped) | create child; change child value; delete child; move order to another customer; enters where (new order); leaves where (ship) | Order within credit is accepted; Item quantity change adjusts amounts and balance; Deleting an item adjusts amounts and balance; Moving an order to another customer adjusts both balances; Shipping an order removes it from the balance |
| Order.amount_total (sum) | create; change; delete; move item to another order | Order within credit is accepted; Item quantity change adjusts amounts and balance; Deleting an item adjusts amounts and balance; Moving an item to another order adjusts both orders |
| Item.amount (formula) | change quantity; change unit_price (via product); change discount_percent | Item quantity change adjusts amounts and balance; Changing an item's product re-copies its price; Approving the discount reduces green items by 10% |
| Item.unit_price (copy) | create (copied); change FK product | Order within credit is accepted; Changing an item's product re-copies its price |

## Order Fulfillment (`order_to_cash/order_fulfillment.py`)

| Rule | Planned scenarios | Scenario |
|---|---|---|
| Rule.state fulfillment_status | initial Started; submit routed both ways; approve; reject; ship; cancel; action not allowed in state; direct state set rejected | New order starts Started and Unpaid; Submitting with more than 10 green units goes to Discount Review; Submitting with 10 green units goes to Submitted; Approving the discount reduces green items by 10%; Rejecting the discount keeps full price; Paid order ships; Cancelling a Started order; Cancel is not allowed once Shipped; State cannot be set directly |
| Item.is_green (copy) | create; change FK product | Submitting with more than 10 green units goes to Discount Review; Changing an item to a green product counts its green units |
| Order.green_quantity (sum, where green) | create; change qty; delete; enters where; leaves where | Submitting with more than 10 green units goes to Discount Review; Green quantity follows quantity changes and deletes; Changing an item to a green product counts its green units (enters); Changing a green item to a non-green product (leaves) |
| Order.item_count (count) | create; delete; move to another order | Submit needs at least one item; Deleting an item adjusts amounts and balance; Moving an item to another order adjusts both orders |
| Order.submit_needs_items | rejected; accepted | Submit needs at least one item; Submitting with 10 green units goes to Submitted |
| Order.record_submit | submitted_on set | Submitting with 10 green units goes to Submitted |
| Order.discount_decision_by_manager | rejected (sales user); accepted (manager) | Only a manager may approve the discount; Approving the discount reduces green items by 10% |
| Order.approve_discount (event) + Item.discount_percent (formula) | approver and time recorded; green items 10%, total and balance follow | Approving the discount reduces green items by 10% |
| Order.ship_needs_payment | rejected (not paid); accepted (paid) | Shipping before payment is rejected; Paid order ships |
| Order.set_date_shipped | date set on ship | Paid order ships |
| Order.order_locked | change while Started accepted; change once Submitted rejected; item added once Submitted rejected | Order notes change while Started; Submitted order cannot be changed |
| Item.item_locked | quantity change while Started accepted; once Submitted rejected | Item quantity change adjusts amounts and balance; Submitted order cannot be changed |

## Order Payment (`order_to_cash/order_payment.py`)

| Rule | Planned scenarios | Scenario |
|---|---|---|
| Rule.state payment_status | initial Unpaid; invoice; pay; pay before invoice rejected | New order starts Started and Unpaid; Submitted order is invoiced and paid; Pay before invoice is rejected |
| Order.invoice_needs_submitted | rejected (Started); accepted (Submitted) | Invoice before submit is rejected; Submitted order is invoiced and paid |

## App Integration (`order_to_cash/app_integration.py`)

| Rule | Planned scenarios | Scenario |
|---|---|---|
| Order.shipping_publish | fires when Shipped; does not fire otherwise | Shipped order is published to Kafka; Unshipped order change is not published |

## NOT covered

- **Customer.balance, an order leaving "shipped" (unship):** not reachable. A Shipped order is locked (date_shipped is in the Order lock), and no transition leaves Shipped.
