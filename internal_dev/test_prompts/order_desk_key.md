# Answer key: order_desk.prompt

Kept out of the prompt, which the build reads (including its // lines).

What each requirement is, for the reviewer (the build must not read this):
  Taking Orders 2-4   States (Rule.state), Constants (5000), Existence check (at least one Item), Lock
  Credit Limit 1      Audit
  Everyone 1          Stamping
  Customers 1-2       Types (wholesale / retail), Constants (5%)
  Payments 1          Disbursal (Allocate)
  Warehouse 1         Integration (Kafka, on entering a state)
Expected: ad-libs.md "Patterns recognized" has a row for each; no dicts of allowed state changes, no event per button,
no query in an event to find the oldest unpaid Order.

## About the test

Test prompt: logic patterns described WITHOUT naming them (Dec 10 2026).
Checks that "implement reqs" recognizes them from docs/training/logic_patterns.md (project CE 3.83) and lists each
in ad-libs.md under "Patterns recognized", with the phrase that matched.

Needs a Manager built from gold after Dec 10 2026 (a BLT): the project must have docs/training/logic_patterns.md.
Paste this into the Manager:
  Create order_desk from internal_dev/test_prompts/order_desk.prompt
  (or give the full path to this file)


The prompt itself carries no hint: its // lines are read by the build, so this file holds everything else.
