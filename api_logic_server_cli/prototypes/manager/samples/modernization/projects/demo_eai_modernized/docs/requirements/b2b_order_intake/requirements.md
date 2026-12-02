<!-- Verbatim excerpt of docs/requirements/order_entry/requirements.md (project copy, with build decisions). -->

## 6. B2B Order Intake

Feature: B2B Order Intake

**R9. Orders arrive as partner messages.** A partner order (`message_formats/order_b2b.json`) arrives on Kafka topic `order_b2b`, or by `POST /OrderB2B` (JSON body), and becomes one order with its items:
- `Account` → the order's customer, found by `name`
- `Notes` → `notes`
- `CreatedOn` = today's date
- each entry of `Items`: `Name` → the item's product, found by `name`; `QuantityOrdered` → `quantity`

Prices, amounts, totals, balance and the credit check then follow from R1–R7: a B2B order that exceeds the customer's credit is rejected like any other.
**Pattern:** inbound messages.
*Source:* `app/integration.py` lines 12–31, 34–43; `app/api.py` lines 137–140.

**R10. B2B message validation.** The whole message is rejected (nothing saved) when:
- the customer is unknown: `unknown customer: '<Account>'` (HTTP 422)
- `Items` is missing or empty: `order has no Items` (HTTP 400)
- a product is unknown: `unknown product: '<Name>'` (HTTP 422)
- a `QuantityOrdered` is not a positive integer: `bad QuantityOrdered for '<Name>': <value>` (HTTP 400)

*Source:* `app/integration.py` lines 14–19, 24–29, 41–43; `app/api.py` lines 61–68.

**R11. The consumer survives bad messages.** A message the consumer cannot process is logged (`message on <topic> rejected: <error>`) and skipped; the consumer keeps running. Consumer group `demo_eai_native`, reading from the earliest offset, auto-commit.
*Source:* `app/integration.py` lines 46–63.

**R12. Test without a broker.** `GET /consume_debug/<topic>?file=<path>` runs the same parse-and-save on a message read from a file under the project directory, and returns the new order's id.
*Source:* `app/api.py` lines 142–150.

**Finding:** **validation on one path only.** The positive-quantity check (R10) and the `CreatedOn` default (R9) exist only in the B2B mapping. An order entered through REST gets no `CreatedOn`, and an item entered through REST may have a zero or negative quantity.

**Decision for the build (2026-12-01):** **both, on every path** (REST too): quantity must be positive, and `CreatedOn` defaults to today.

**Finding:** customers and products are matched by **name, first match**; names are not unique in the schema, so a duplicate name picks an arbitrary row (`app/integration.py` lines 14, 24).

---
