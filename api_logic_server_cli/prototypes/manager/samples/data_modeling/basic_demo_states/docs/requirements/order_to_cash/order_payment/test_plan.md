# Test plan: Order Payment

Written before the tests (testing.md Step 2b): one row per rule.

| Rule | Matrix cases | Scenario |
|---|---|---|
| `Order.payment_status` (Rule.state) | new Order Unpaid; invoice; pay; action not allowed from the state || New Order is Unpaid; Invoice a Submitted Order, then pay it; Pay before Invoice is rejected |
| `Order.submitted_before_invoice` (transition constraint) | accepted (Submitted); rejected (Started) || Invoice a Submitted Order, then pay it; Invoice before Submit is rejected |

**Close-out (Step 4d):** every row names its scenarios. NOT covered: none.
