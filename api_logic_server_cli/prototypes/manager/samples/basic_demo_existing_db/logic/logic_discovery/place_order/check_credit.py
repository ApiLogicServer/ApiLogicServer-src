"""
On Placing Orders, Check Credit
    1. The Customer's balance is less than the credit limit
    2. The Customer's balance is the sum of the unshipped Order amount_total
    3. The Order's amount_total is the sum of the Item amount
    4. The Item amount is the quantity * unit_price
    5. The Item unit_price is copied from the Product unit_price
"""
from logic_bank.logic_bank import Rule
from database import models


def declare_logic():
    Rule.constraint(validate=models.Customer, as_condition=lambda row: row.credit_limit is None or row.balance < row.credit_limit, error_msg="Customer balance ({row.balance}) exceeds credit limit ({row.credit_limit})", name="credit_limit_check")
    Rule.sum(derive=models.Customer.balance, as_sum_of=models.Order.amount_total, where=lambda row: row.date_shipped is None)
    Rule.sum(derive=models.Order.amount_total, as_sum_of=models.Item.amount)
    Rule.formula(derive=models.Item.amount, as_expression=lambda row: row.quantity * row.unit_price)
    Rule.copy(derive=models.Item.unit_price, from_parent=models.Product.unit_price)
