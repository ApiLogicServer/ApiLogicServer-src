# order_entry: Test Plan

Coverage plan (testing.md COVERAGE MATRIX), one row per rule, written before any test file. The Scenario column is the
close-out: the scenario that covers the row, or NOT covered and why.

| Rule (requirement) | Planned scenarios | Scenario |
|---|---|---|
| `Item.unit_price` copy from Product (R1) | create: copied; change FK to another product: re-copied; product price change: item not repriced | Item price is copied from the product; Changing the item's product re-copies the price; A product price change does not reprice existing items |
| `Item.amount` formula (R2) | change quantity | Changing the quantity recomputes the amount |
| `Order.amount_total` sum (R3) | create item; change quantity; delete item; move item to another order (both adjust) | Adding items totals the order; Changing the quantity recomputes the amount; Deleting an item reduces the order total; Moving an item to another order adjusts both orders |
| `Order.ItemList` cascade delete (R4) | delete order: items gone, balance adjusts | Deleting an order deletes its items |
| Parent must exist (R5, LogicBank built-in) | order with unknown customer rejected | An order for an unknown customer is rejected |
| `Product.count_suppliers` count (decision) | add a supplier link; delete it | Product supplier count follows its supplier links |
| `Customer.balance` sum where unshipped (R6) | enters (unship) / leaves (ship) the set; move order to another customer (both adjust) | Shipping an order removes it from the balance; Unshipping an order adds it back to the balance; Moving an order to another customer adjusts both balances |
| `Customer.credit_limit_check` constraint (R7) | accepted; at the boundary; rejected (message); credit limit lowered below balance; null limit = no limit | An order within the credit limit is accepted; An order exactly at the credit limit is accepted; An order over the credit limit is rejected; Lowering the credit limit below the balance is rejected; A customer with no credit limit has no limit |
| `Order.shipping_publish` event (R8) | fires on null → date; fires on insert already shipped; not on re-date; not on an unshipped change | Shipping an order publishes it; An order inserted already shipped is published; Re-dating a shipped order does not publish again; Changing an unshipped order does not publish |
| `Order.created_on_default` event (R9, decision) | REST order without CreatedOn gets today | A REST order gets today's CreatedOn |
| `Item.quantity_positive` constraint (R10, decision) | REST item with quantity 0 rejected; positive accepted | A REST item with zero quantity is rejected (accepted case: every scenario that adds an item) |
| B2B mapper (R9, R10) | POST creates priced order; unknown customer 422; no Items 400; unknown product 422; bad quantity 400; over credit rejected, nothing saved; no token 401 | A partner order posted to /OrderB2B is created and priced; A partner order for an unknown customer is rejected; A partner order with no Items is rejected; A partner order with an unknown product is rejected; A partner order with a bad quantity is rejected; A partner order over the credit limit is rejected; A partner order without a token is rejected |
| order_b2b subscribe pipeline (R9, R11, R12) | delivered message creates the order (live or simulated); rejected message leaves blob with error_text (live only) | An inbound order message delivered to topic order_b2b creates the order; A rejected inbound message is recorded on its blob (live Kafka only) |
| Security (R13, R14) | no token 401; /health open; sales sees credit ≥ 3000 or balance > 0 only | A request without a token is rejected; The health check needs no token; A sales user sees only qualifying customers |

**NOT covered:** none.
