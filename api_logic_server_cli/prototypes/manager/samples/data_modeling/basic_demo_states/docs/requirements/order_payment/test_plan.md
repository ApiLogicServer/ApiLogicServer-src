# Test plan: Order Payment

Rules: logic/logic_discovery/order_to_cash/order_payment.py. Feature: `Order Payment` (features/order_payment.feature).

| Rule | Scenarios required (coverage matrix) | Scenario |
|---|---|---|
| Rule.state Order.payment_status (transition rows) | initial state; each transition; an action not allowed | Order Fulfillment / New order starts Started and Unpaid; Submitted order is invoiced and paid; Pay before invoice is rejected |
| Order.invoice_needs_submitted (constraint, on entering Invoiced) | accepted; rejected | Submitted order is invoiced and paid; Invoice before submit is rejected |
