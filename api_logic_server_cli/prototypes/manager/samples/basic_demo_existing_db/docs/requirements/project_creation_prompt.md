Copied verbatim from samples/prompts/basic_demo_existing_db.prompt:

```text
// Executable Requirements - basic_demo

// Paste this entire text into your Coding Assistant
// Or, paste just this: Create basic_demo_existing_db from samples/prompts/basic_demo_existing_db.prompt

Create basic_demo_existing_db from samples/dbs/basic_demo.sqlite

Include a notes field for orders.

On Placing Orders, Check Credit    
    1. The Customer's balance is less than the credit limit
    2. The Customer's balance is the sum of the unshipped Order amount_total
    3. The Order's amount_total is the sum of the Item amount
    4. The Item amount is the quantity * unit_price
    5. The Item unit_price is copied from the Product unit_price

Use case: App Integration
    1. Publish the Order to Kafka topic 'order_shipping' when the date_shipped becomes not None.
```
