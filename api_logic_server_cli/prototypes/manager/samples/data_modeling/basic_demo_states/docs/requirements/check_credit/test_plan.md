# Test plan: Check Credit

Rules: logic/logic_discovery/order_to_cash/place_order/check_credit.py. Feature: `Check Credit` (test/api_logic_server_behave/features/check_credit.feature).

| Rule | Scenarios required (coverage matrix) | Scenario |
|---|---|---|
| Customer.credit_limit_check: balance <= credit_limit | accepted; accepted at the boundary; rejected | Order within credit is accepted; Balance exactly at the credit limit is accepted; Order over credit is rejected |
| Customer.balance = sum(Order.amount_total where unshipped, not Cancelled) | create child; change value; delete child; move to another parent; enters / leaves the where | Order within credit is accepted (create); Item quantity change adjusts amounts and balance (change); Deleting an item adjusts amounts and balance (delete); Moving an order to another customer adjusts both balances (move); Shipping an order removes it from the balance (leaves: shipped); Order Fulfillment / Cancelling a Started order (leaves: Cancelled) |
| Order.amount_total = sum(Item.amount) | create; change; delete; move to another Order | Order within credit is accepted; Item quantity change adjusts amounts and balance; Deleting an item adjusts amounts and balance; Moving an item to another order adjusts both orders |
| Item.amount = quantity * unit_price, less discount_percent | each input: quantity, unit_price, discount_percent | Item quantity change adjusts amounts and balance (quantity); Changing an item's product re-copies its price (unit_price); Order Fulfillment / Approving the discount reduces green items by 10% (discount_percent) |
| Item.unit_price = copy(Product.unit_price) | create (copied); change the FK to another Product | Order within credit is accepted (copied); Changing an item's product re-copies its price |
