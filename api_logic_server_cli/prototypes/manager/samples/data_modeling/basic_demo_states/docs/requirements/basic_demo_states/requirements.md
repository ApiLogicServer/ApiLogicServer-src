# basic_demo_states: Requirements

As given: [project_creation_prompt.md](../project_creation_prompt.md). Two clauses were changed by the user's decision at build time
(Dec 9 2026), to resolve conflicts the build raised: Check Credit 2 (Cancelled Orders) and 4 / Approve Discount (the discount).
See [ad-libs.md](ad-libs.md).

Create basic_demo_states from samples/dbs/basic_demo.sqlite, and add security.

Process: Order to Cash

On Placing Orders, Check Credit
    1. The Customer's balance is less than the credit limit
    2. The Customer's balance is the sum of the unshipped Order amount_total, excluding Cancelled Orders
    3. The Order's amount_total is the sum of the Item amount
    4. The Item amount is the quantity * unit_price, less the Item's discount percent
    5. The Item unit_price is copied from the Product unit_price

Order Fulfillment: an Order moves through fulfillment states, by actions (buttons on the Order form)
    1. A new Order is Started.
    2. Submit: a Started Order goes to Discount Review if it has more than 10 units of green Products, otherwise to Submitted.
       The Order must have at least one Item. Record when it was submitted.
    3. Approve Discount: a Discount Review Order goes to Submitted, and its green Items get a discount percent of 10.
       Only a manager may approve. Record who approved it (the user name) and when.
    4. Reject Discount: a Discount Review Order goes to Submitted, at full price. Only a manager may reject.
    5. Ship: a Submitted Order goes to Shipped, and sets date_shipped. It must be Paid first.
    6. Cancel: a Started, Discount Review or Submitted Order goes to Cancelled.
    7. Once Submitted, the Order and its Items cannot be changed, except by these actions.

Order Payment: an Order moves through payment states, by actions (buttons on the Order form)
    1. A new Order is Unpaid.
    2. Invoice: an Unpaid Order goes to Invoiced. It must be Submitted (fulfillment) first.
    3. Pay: an Invoiced Order goes to Paid.

Use case: App Integration
    1. Publish the Order to Kafka topic 'order_shipping' when it is Shipped.
