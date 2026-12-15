# Test plan: Check Credit (On Placing Orders)

Written before the tests (testing.md Step 2b): one row per rule, the scenarios the COVERAGE MATRIX requires.
Test data: each scenario makes its own Customer (credit limit 1000) and Products (Part, 100.00; Green Part, 10.00, green).

| Rule | Matrix cases | Scenario |
|---|---|---|
| `Customer.credit_limit_check` (constraint) | accepted; boundary (balance = limit); rejected on create; rejected on a change || Order within credit is accepted; Balance equal to credit limit is accepted; Order over credit is rejected; Quantity raised over credit is rejected |
| `Customer.balance` (sum, where unshipped and not Cancelled) | create; change; delete; move to another Customer; enters (new Order); leaves (Cancelled; Shipped) || Order within credit is accepted (create, enters); Quantity change adjusts amount, total and balance (change); Deleting an Item reduces total and balance (delete); Moving an Order to another Customer adjusts both balances (move); Cancelling an Order removes it from the balance, Shipping an Order removes it from the balance (leaves). NOT covered: deleting an Order: Order has no cascade to its Items, so deleting one with Items would orphan them (an open question, not a test) |
| `Order.amount_total` (sum) | create; change; delete; move an Item to another Order || Order within credit is accepted; Quantity change adjusts amount, total and balance; Deleting an Item reduces total and balance; Moving an Item to another Order adjusts both totals |
| `Item.amount` (formula) | change quantity; unit_price (copied, below); discount_percent (approve, in Order Fulfillment) || Quantity change adjusts amount, total and balance; Changing the Product re-copies the unit price; Manager approves the discount (Order Fulfillment) |
| `Item.unit_price` (copy) | create (copied); change the Product (re-copied) || Unit price is copied from the Product; Changing the Product re-copies the unit price |

**Close-out (Step 4d):** every row names its scenarios. NOT covered: 1.
