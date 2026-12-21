# Test Plan — demo_eai

Coverage plan for `create tests from rules` (docs/training/testing.md, Step 2b): one row per rule, with the scenarios
the coverage matrix requires. Written before any test file; the Scenario column is the close-out (Step 4d).

Features are named as the requirement `Feature:` lines in `requirements.md`. Test data is unique per scenario
(timestamped customers), so the suite is repeatable. Prices checked in the database first: Gadget 150, Widget 90,
Doodad 110, Thingamajig 5075.

## Check Credit (§1)

| Rule | Required scenarios | Scenario |
|---|---|---|
| `Item.unit_price` copy from Product | create (copied); change the item's product (re-copied) |Order within the credit limit is accepted; Changing an item's product re-copies the price |
| `Item.amount` formula (quantity * unit_price) | change quantity; change unit_price (via product) |Changing an item quantity adjusts the totals; Changing an item's product re-copies the price |
| `Order.amount_total` sum of Item.amount | create item; change item amount; delete item; move item to another order |Adding an item adjusts the totals; Changing an item quantity adjusts the totals; Deleting an item adjusts the totals; Moving an item to another order adjusts both orders |
| `Customer.balance` sum of Order.amount_total where date_shipped is None | create order; change order total; delete order; move order to another customer; enters where (unship); leaves where (ship) |Order within the credit limit is accepted; Changing an item quantity adjusts the totals; Deleting an order reduces the balance; Moving an order to another customer adjusts both balances; Unshipping an order adds it back to the balance; Shipping an order removes it from the balance |
| `Customer.credit_limit_check` constraint balance <= credit_limit | accepted; accepted at the boundary (equal); rejected on create; rejected on a change (quantity raised) |Order within the credit limit is accepted; Order exactly at the credit limit is accepted; Order over the credit limit is rejected; Raising an item quantity over the credit limit is rejected |

## B2B API — Accept orders from external partners (§2)

| Rule / artifact | Required scenarios | Scenario |
|---|---|---|
| OrderB2B service (mapper, lookups by name) | accepted order (totals by rules); rejected over credit (400, request kept with error_text) |Partner order is accepted and priced by the rules; Partner order over the credit limit is rejected |

## Kafka Subscribe — order_b2b (§3)

| Rule / artifact | Required scenarios | Scenario |
|---|---|---|
| Consumer 1 + bridge (`OrderB2bMessage.order_b2b_publish`) + Consumer 2 | message for a known customer creates the order (mode-aware) |Order message for a known customer creates the order |
| rejected message | unknown customer leaves a blob with error_text, is_processed 0 (live Kafka only) |Order message for an unknown customer is kept with its error (live Kafka only) |

## Kafka Publish — order_shipping (§4)

| Rule | Required scenarios | Scenario |
|---|---|---|
| `Order.shipping_publish` after_flush, when_condition date_shipped set | fires on ship; does not fire while unshipped; does not fire again while shipped (edit a shipped order) |Shipping an order publishes it to order_shipping; An unshipped order is not published; Changing a shipped order does not publish it again |

## Row-Level Security (§5)

| Rule | Required scenarios | Scenario |
|---|---|---|
| Grant Customer to sales: credit_limit >= 3000 or balance > 0 | high-limit customer visible; balance > 0 visible; low limit and no balance hidden |Sales sees customers with a high credit limit; Sales sees customers with a balance; Sales does not see low-limit customers with no balance |

## Order Flow Dashboard (§6)

Per-day totals: "move" = change the stamped day key (CreatedOnDay) to another day; both days adjust.

| Rule | Required scenarios | Scenario |
|---|---|---|
| `DailyFlow.order_count` count of Order, insert_parent | create; delete; move to another day |A new order is counted in today's totals; Deleting an order removes it from today's totals; Moving an order to another day adjusts both days |
| `DailyFlow.order_amount` sum of Order.amount_total, insert_parent | create; change the order's amount; delete; move to another day |A new order is counted in today's totals; Changing an order's amount adjusts today's amount; Deleting an order removes it from today's totals; Moving an order to another day adjusts both days |
| `DailyFlow.message_received_count` count of OrderB2bMessage | create (message delivered) |A processed message is counted |
| `DailyFlow.message_processed_count` count where is_processed | enters (processed); leaves (set back to not processed) |A processed message is counted; A message set back to not processed is pending |
| `DailyFlow.message_rejected_count` count where error_text is not None | enters (error recorded); leaves (error cleared) |A rejected message is counted, and clearing its error makes it pending (live Kafka only) |
| `DailyFlow.message_pending_count` formula received − processed − rejected | each input: received, processed, rejected |A message set back to not processed is pending (processed); A rejected message is counted, and clearing its error makes it pending (received, rejected) |
| `DailyFlow.request_received_count` count of OrderB2bRequest | create (request posted) |Accepted and rejected requests are counted |
| `DailyFlow.request_processed_count` count where is_processed | enters (accepted request); leaves (set back) |Accepted and rejected requests are counted; A request set back to not processed is pending |
| `DailyFlow.request_rejected_count` count where error_text is not None | enters (rejected request) |Accepted and rejected requests are counted. NOT covered: leaves (an error cleared on a request); the API never clears one |
| `DailyFlow.request_pending_count` formula received − processed − rejected | each input: received, processed, rejected |Accepted and rejected requests are counted (received, rejected); A request set back to not processed is pending (processed) |
| day with no activity shows zero (chart service) | the dashboard chart answers, with 30 days |The dashboard charts the last 30 days |

**Close-out:** 33 scenarios in 6 features; every row names its scenarios. NOT covered: 1 cell (a request's error cleared: no path in the API does it).
