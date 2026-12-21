"""
B2B Order mapper (OrderB2B API): maps the partner order format (message_formats/order_b2b.json) to Order and Item rows.
The traceability anchor (Feature: B2B Order Integration) is on api/api_discovery/order_b2b_service.py, which calls this mapper.
"""
from integration.system.RowDictMapper import RowDictMapper
from database import models


class OrderB2BMapper(RowDictMapper):
    def __init__(self):
        """
        Order mapper: maps the partner order to an Order.
        - 'Account' maps to Customer, looked up by name
        - 'Notes' maps to Order.notes
        - 'Items' maps to the Order's Items (ItemB2BMapper)
        """
        mapper = super(OrderB2BMapper, self).__init__(
            model_class=models.Order,
            alias="Order",
            fields=[
                (models.Order.notes, "Notes"),
                # customer_id: set by the parent lookup; amount_total: derived by the rules; CreatedOn: stamped
            ],
            parent_lookups=[
                (models.Customer, [(models.Customer.name, 'Account')])
            ],
            related=[
                ItemB2BMapper()
            ]
        )
        return mapper


class ItemB2BMapper(RowDictMapper):
    def __init__(self):
        """
        Item mapper: maps each partner item to an Item.
        - 'Name' maps to Product, looked up by name
        - 'QuantityOrdered' maps to Item.quantity
        """
        mapper = super(ItemB2BMapper, self).__init__(
            model_class=models.Item,
            alias="Items",
            fields=[
                (models.Item.quantity, "QuantityOrdered"),
                # unit_price: copied from the Product by the rules; amount: quantity * unit_price
            ],
            parent_lookups=[
                (models.Product, [(models.Product.name, 'Name')])
            ],
            isParent=False
        )
        return mapper
