"""
FEATURE: Place Order
=====================

SCENARIO: Bad Order Custom Service
    When Order Placed with excessive quantity
    Then Rejected per CHECK CREDIT LIMIT

LOGIC DESIGN: ("Cocktail Napkin Design")
========================================
    Customer.Balance <= CreditLimit
    Customer.Balance = Sum(Order.AmountTotal where unshipped and ready)
    Order.AmountTotal = Sum(OrderDetail.Amount)
    OrderDetail.Amount = Quantity * UnitPrice
    OrderDetail.UnitPrice = copy from Product
"""

import datetime
from decimal import Decimal
from logic_bank.exec_row_logic.logic_row import LogicRow
from logic_bank.logic_bank import Rule
from database.models import *


def declare_logic():

    #als: basic rules - 5 rules vs 200 lines of code: https://github.com/valhuber/LogicBank/wiki/by-code
    Rule.constraint(validate=Customer,       # logic design translates directly into rules
        as_condition=lambda row: row.Balance <= row.CreditLimit,
        error_msg="balance ({round(row.Balance, 2)}) exceeds credit ({round(row.CreditLimit, 2)})",
        name="credit_limit_check")

    Rule.sum(derive=Customer.Balance,        # adjust iff AmountTotal or ShippedDate or CustomerID changes
        as_sum_of=Order.AmountTotal,
        where=lambda row: row.ShippedDate is None and row.Ready == True)  # adjusts - *not* a sql select sum...

    Rule.sum(derive=Order.AmountTotal,       # adjust iff Amount or OrderID changes
        as_sum_of=OrderDetail.Amount)

    Rule.formula(derive=OrderDetail.Amount,  # compute price * qty
        as_expression=lambda row: row.UnitPrice * row.Quantity)

    Rule.copy(derive=OrderDetail.UnitPrice,  # get Product Price (e,g., on insert, or ProductId change)
        from_parent=Product.UnitPrice)

    Rule.count(derive=Customer.UnpaidOrderCount,
        as_count_of=Order,
        where=lambda row: row.ShippedDate is None)  # *not* a sql select sum...

    Rule.count(derive=Customer.OrderCount, as_count_of=Order)

    Rule.count(derive=Order.OrderDetailCount, as_count_of=OrderDetail)

    Rule.formula(derive=Order.OrderDate,
                 as_expression=lambda row: datetime.datetime.now())

    """
        Simplify data entry with defaults
    """

    def customer_defaults(row: Customer, old_row: Customer, logic_row: LogicRow):
        if row.Balance is None:
            row.Balance = 0
        if row.CreditLimit is None:
            row.CreditLimit = 1000

    def order_defaults(row: Order, old_row: Order, logic_row: LogicRow):
        if row.Freight is None:
            row.Freight = 10
        if row.AmountTotal is None:
            row.AmountTotal = 0
        if row.Ready is None:  # if not set in UI, set to False for do_not_ship_empty_orders()
            row.Ready = False

    def order_detail_defaults(row: OrderDetail, old_row: OrderDetail, logic_row: LogicRow):
        if row.Quantity is None:
            row.Quantity = 1
        if row.Discount is None:
            row.Discount = 0

    Rule.early_row_event(on_class=Customer, calling=customer_defaults, name="customer_defaults")
    Rule.early_row_event(on_class=Order, calling=order_defaults, name="order_defaults")
    Rule.early_row_event(on_class=OrderDetail, calling=order_detail_defaults, name="order_detail_defaults")

    """
        #als: STATE TRANSITION LOGIC: a transition constraint (when_condition), checked only when the
        Order is shipped (ShippedDate becomes set), not on every later change to a shipped Order
    """
    Rule.constraint(validate=Order,       # Do not ship orders that are not ready
        when_condition=lambda row: row.ShippedDate is not None,
        as_condition=lambda row: row.Ready == True,
        error_msg="Cannot Ship Order that is not Ready",
        name="ship_ready_orders_only")

    """
        #als: Commit Constraints (which reflect sum/count values): checked after the whole transaction,
        so an Order inserted with its Items sees its final OrderDetailCount (min-cardinality)
    """
    Rule.commit_constraint(validate=Order,  # Do not ship (or make Ready) an empty order
        as_condition=lambda row: row.OrderDetailCount > 0 or (row.ShippedDate is None and row.Ready != True),
        error_msg="Empty Order - Cannot Ship or Make Ready",
        name="do_not_ship_empty_orders")
