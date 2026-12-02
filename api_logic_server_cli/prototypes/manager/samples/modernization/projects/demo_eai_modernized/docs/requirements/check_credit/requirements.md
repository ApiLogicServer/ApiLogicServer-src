<!-- Verbatim excerpt of docs/requirements/order_entry/requirements.md (project copy, with build decisions). -->

## 4. Check Credit

Feature: Check Credit

**R6. Customer balance.** A customer's `balance` = the sum of the `amount_total` of their orders that are not shipped (`date_shipped` is null). It adjusts when an order's total changes, when an order is shipped or unshipped, added, deleted, or moved to another customer (both customers adjust).
**Pattern:** sum (with a condition).
*Source:* `app/logic.py` lines 45–47, 55–56, 67, 76–81.

**R7. Balance may not exceed the credit limit.** After every change that affects it (an order or item change, or a change to the customer's `credit_limit`), a customer's `balance` must not exceed their `credit_limit`. The whole transaction is rejected with the message `<name>: balance <balance> exceeds credit limit <credit_limit>` (HTTP 400).
**Pattern:** constraint.
*Source:* `app/logic.py` lines 10–11, 50–51, 82–85; `app/api.py` lines 61–64.

**Finding:** a **new customer's balance is null**, not 0: balance is not writable through the API (`app/api.py` line 84) and a new customer is not recomputed until their first order (`app/logic.py` line 50, `obj not in session.new`).

**Finding:** a customer with a **null `credit_limit`** cannot take an order: `balance > None` raises a Python `TypeError` (`app/logic.py` line 84), an HTTP 500, not a credit message.

**Decision for the build (2026-12-01, asked at build time):** null `credit_limit` means **no limit**.
