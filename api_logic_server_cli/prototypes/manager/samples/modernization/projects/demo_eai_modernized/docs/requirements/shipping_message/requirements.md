<!-- Verbatim excerpt of docs/requirements/order_entry/requirements.md (project copy, with build decisions). -->

## 5. Ship Order: Shipping Message

Feature: Shipping Message

**R8. Publish shipped orders.** When an order's `date_shipped` is set (changed to a non-null value, or the order is inserted already shipped), the order is published to Kafka topic `order_shipping`, once the transaction commits (not if it rolls back). Message: `message_formats/order_shipping.json`: `order_id`, `order_date` (`CreatedOn`, as text), `customer_name`, `total` (`amount_total`), and `items` (each item's `quantity`, `product_name`, `unit_price`, in item id order).
**Pattern:** integration side effect.
*Source:* `app/logic.py` lines 48–49, 68–69, 91–103 (message), 106–115 (publish after commit, discard on rollback); `app/messaging.py` lines 24–29.

- With no broker configured (`KAFKA_SERVER` unset), the message is recorded but not sent ("simulated" mode), and `GET /kafka_log` lists what was published. *Source:* `app/messaging.py` lines 7, 11–21; `app/api.py` lines 86–92.
- A failed delivery is logged, not raised: the order stays shipped. *Source:* `app/messaging.py` lines 27–29.

**Finding:** changing `date_shipped` **from one date to another** publishes the order again (the test is "changed and not null", `app/logic.py` line 48). [inferred] probably unintended.

**Decision for the build (2026-12-01):** publish **only when `date_shipped` goes from null to a date** (or the order is inserted shipped); re-dating a shipped order does not publish again.

**Note for the build** [inferred]: the legacy publishes *after commit*. Publishing from an after-flush event is earlier (inside the transaction); keep the after-commit timing so a rejected transaction (eg R7) publishes nothing.
