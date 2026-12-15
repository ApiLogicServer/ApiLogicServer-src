Copied verbatim from samples/prompts/basic_demo_states.prompt:

```text
// Executable Requirements - basic_demo_states:
//   an Order transitions through states, by actions (buttons)

// Paste this entire text into your Coding Assistant
// Or, paste just this:
//   Create basic_demo_states from samples/prompts/basic_demo_states.prompt

// The requirements name the states and actions; they do not design the tables.
// Recognizing the states, and adding them to the schema,
//   is part of what this sample shows.
// The process heading groups the logic:
//   expect logic/logic_discovery/order_to_cash/, with the use cases beneath it.
// Levels (Docs: Exec-Reqmts, Adapting to Your Methodology): Process > Use case > Requirement > Rule.
//   Placing Orders is a use case with its own requirement (Check Credit).
//   Order Fulfillment and Order Payment are process-level requirements: each is one lifecycle
//   (one Rule.state) that several use cases (Submit, Ship, Pay...) act on, so they are not split by action.
//   Notify Shipping is a plain requirement (it was 'Use case: App Integration': not something a user does).
// Deliberate conflict, for testing: Check Credit 4 (Item amount)
//   vs Approve Discount (green Items get 10% off).
//   Resolution, once we have seen what a build does with it:
//     Check Credit 4:   The Item amount is the quantity * unit_price,
//                       less the Item's discount percent
//     Approve Discount: ... and its green Items get a discount percent of 10.
//   The transition sets an input (discount percent);
//   the existing formula derives the amount.

Create basic_demo_states from samples/dbs/basic_demo.sqlite, and add security.

Process: Order to Cash

On Placing Orders, Check Credit
    1. The Customer's balance is less than the credit limit
    2. The Customer's balance is the sum of the unshipped, not Cancelled,
       Order amount_total
    3. The Order's amount_total is the sum of the Item amount
    4. The Item amount is the quantity * unit_price
    5. The Item unit_price is copied from the Product unit_price

Order Fulfillment: an Order transitions through fulfillment states,
by actions (buttons on the Order form)
    1. A new Order is Started.
    2. Submit: a Started Order goes to Discount Review if it has more than
       10 units of green Products, otherwise to Submitted.
       The Order must have at least one Item. Record when it was submitted.
    3. Approve Discount: a Discount Review Order goes to Submitted,
       and its green Items get a 10% discount.
       Only a manager may approve.
       Record who approved it (the user name) and when.
    4. Reject Discount: a Discount Review Order goes to Submitted,
       at full price.
       Only a manager may reject.
    5. Ship: a Submitted Order goes to Shipped, and sets date_shipped.
       It must be Paid first.
    6. Cancel: a Started, Discount Review or Submitted Order goes to Cancelled.
    7. Once Submitted, the Order and its Items cannot be changed,
       except by these actions.

Order Payment: an Order transitions through payment states,
by actions (buttons on the Order form)
    1. A new Order is Unpaid.
    2. Invoice: an Unpaid Order goes to Invoiced.
       It must be Submitted (fulfillment) first.
    3. Pay: an Invoiced Order goes to Paid.

Notify Shipping:
    1. Publish the Order to Kafka topic 'order_shipping' when it is Shipped.
```
