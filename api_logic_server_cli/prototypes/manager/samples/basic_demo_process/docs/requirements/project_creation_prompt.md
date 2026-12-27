Copied verbatim from samples/requirements/basic_demo_process/create_script.md. This sample was built from an earlier version of the prompt, in two files; App Integration was added on 12/26/2026, and implemented then. The requirements alone: [requirements_as_given.md](basic_demo_process/requirements_as_given.md); the per-requirement excerpts are in order_to_cash/.

```text
# Create basic_demo_process: Order to Cash

Create project `basic_demo_process` from `samples/dbs/basic_demo.sqlite`, add security using SQL, and implement these requirements.

## Requirements

**Process: Order to Cash**

**Check Credit**, on placing orders:

1. The Customer's balance does not exceed the credit limit.
2. The Customer's balance is the sum of the unshipped, not Cancelled, Order amount_total.
3. The Order's amount_total is the sum of the Item amount.
4. The Item amount is the quantity * unit_price.
5. The Item unit_price is copied from the Product unit_price.

**Order Approval:**

1. When an Order over 1,000 is submitted, it goes to the sales managers for approval, to respond within 2 days.
2. Approve lets it ship. Reject requires a reason, and cancels the Order.
3. If it is not decided in time, it is escalated to the sales director, with 2 more days.

**Order Fulfillment:**

1. A new Order is Started. Submit sends it on; it must have at least one Item.
2. An Order ready to ship (submitted, and approved if it needed approval) goes to the warehouse team.
3. Ship sets date_shipped.
4. An Order not yet shipped can be cancelled.

**App Integration:**

1. When an Order ships, tell the shipping company: send the Order's id to the Kafka topic `order_shipped`.

**Users** (password p): sam (sales, places Orders); joe and ann (sales managers); pat (sales director); wes and kim (warehouse).

**Sample data:** Orders waiting in each queue, and one approval past its deadline.

## Build steps

1. Create the project, and add security using SQL
2. Save the requirements above, word for word, as the project's `docs/requirements/basic_demo_process/requirements.md`, and implement them
3. Create a logic diagram for each requirement (skip if graphviz is not available)
4. Create tests from the rules, using default names; for the escalation, use the timer debug service (no waiting)
5. Run the tests
6. Write the walkthrough for each process with a team queue, and check it against the running server
7. Run the requirements traceability report

When the report is done, print this verbatim: "Next: follow docs/requirements/order_to_cash/walkthrough.md (log in as each user, and see the queues work). Then scan docs/requirements/ad-libs.md (the judgment calls the AI made), and open docs/requirements/Requirements Traceability Report.md (in VS Code: Cmd/Ctrl+Shift+V for the rendered preview)."
```
