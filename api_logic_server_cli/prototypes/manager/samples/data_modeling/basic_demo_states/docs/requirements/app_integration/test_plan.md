# Test plan: App Integration

Rules: logic/logic_discovery/order_to_cash/app_integration.py. Feature: `App Integration` (features/app_integration.feature).

| Rule | Scenarios required (coverage matrix) | Scenario |
|---|---|---|
| Order.shipping_publish (after_flush_row_event, when Shipped) | fires when the condition becomes true; does not fire when it is not | Shipped order is published to Kafka; Unshipped order change is not published |
