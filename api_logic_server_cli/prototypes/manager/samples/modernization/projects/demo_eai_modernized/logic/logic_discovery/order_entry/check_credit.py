"""
Feature: Check Credit

**R6. Customer balance.** A customer's `balance` = the sum of the `amount_total` of their orders that are not shipped (`date_shipped` is null). It adjusts when an order's total changes, when an order is shipped or unshipped, added, deleted, or moved to another customer (both customers adjust).
**Pattern:** sum (with a condition).

**R7. Balance may not exceed the credit limit.** After every change that affects it (an order or item change, or a change to the customer's `credit_limit`), a customer's `balance` must not exceed their `credit_limit`. The whole transaction is rejected with the message `<name>: balance <balance> exceeds credit limit <credit_limit>` (HTTP 400).
**Pattern:** constraint.

**Decision for the build (2026-12-01):** null `credit_limit` means no limit.

version: 1.0
created: 2026-12-01
created_by: claude-opus-5-5
"""
from logic_bank.logic_bank import Rule
from database import models


def declare_logic():
    Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)  # R6
    Rule.constraint(validate=models.Customer, as_condition=lambda row: row.credit_limit is None or row.balance <= row.credit_limit,
                    error_msg="{row.name}: balance {row.balance} exceeds credit limit {row.credit_limit}", name="credit_limit_check")  # R7
