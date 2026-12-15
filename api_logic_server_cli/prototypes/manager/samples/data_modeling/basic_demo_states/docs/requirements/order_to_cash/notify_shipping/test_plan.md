# Test plan: Notify Shipping

Written before the tests (testing.md Step 2b): one row per rule. No broker is configured, so the logic log shows the
publish with "[Note: **Kafka not enabled** ]".

| Rule | Matrix cases | Scenario |
|---|---|---|
| `Order.shipping_publish` (after-flush event, when Shipped) | fires when it becomes true; does not fire when it is not; does not fire again while it stays true || Shipping an Order publishes it; Submitting an Order does not publish; A shipped Order is not published again |

**Close-out (Step 4d):** every row names its scenarios. NOT covered: none.
