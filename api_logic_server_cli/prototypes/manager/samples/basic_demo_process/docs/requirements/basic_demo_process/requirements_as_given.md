<!--
  src/prototypes/manager/samples/requirements/basic_demo_process/docs/requirements/basic_demo_process/requirements.md
  Version: 1.0 (Dec 23, 2026) - first version: two processes, each with a team queue; escalation by a timer
  Executable Requirements spec — run samples/requirements/basic_demo_process/create_script.txt
-->

# basic_demo_process: orders with multi-user process flow

**Process: Order to Cash**

**Check Credit**, on placing orders:

1. The Customer's balance does not exceed the credit limit.
2. The Customer's balance is the sum of the unshipped, not Cancelled, Order amount_total.
3. The Order's amount_total is the sum of the Item amount.
4. The Item amount is the quantity * unit_price.
5. The Item unit_price is copied from the Product unit_price.

**Order Approval:**

1. When an Order over 1,000 is submitted, it goes to the sales managers for approval,
   to respond within 2 days.
2. Approve lets it ship. Reject requires a reason, and cancels the Order.
3. If it is not decided in time, it is escalated to the sales director, with 2 more days.

**Order Fulfillment:**

1. A new Order is Started. Submit sends it on; it must have at least one Item.
2. An Order ready to ship (submitted, and approved if it needed approval)
   goes to the warehouse team.
3. Ship sets date_shipped.
4. An Order not yet shipped can be cancelled.

**App Integration:**

1. When an Order ships, tell the shipping company: send the Order's id
   to the Kafka topic `order_shipped`.

**Users** (password p): sam (sales, places Orders); joe and ann (sales managers);
pat (sales director); wes and kim (warehouse).

**Sample data:** Orders waiting in each queue, and one approval past its deadline.
