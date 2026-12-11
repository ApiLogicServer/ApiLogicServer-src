# coding: utf-8
from sqlalchemy import DECIMAL, DateTime  # API Logic Server GenAI assist
from sqlalchemy import Boolean, Column, DECIMAL, Date, DateTime, ForeignKey, Integer, Numeric, String, Text, text
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base

########################################################################################################################
# Classes describing database for SqlAlchemy ORM, initially created by schema introspection.
#
# Alter this file per your database maintenance policy
#    See https://apilogicserver.github.io/Docs/Project-Rebuild/#rebuilding
#
# Created:  December 10, 2026 16:29:45
# Database: sqlite:////Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/basic_demo_states/database/db.sqlite
# Dialect:  sqlite
#
# mypy: ignore-errors
########################################################################################################################
 
from database.system.SAFRSBaseX import SAFRSBaseX, TestBase
from flask_login import UserMixin
import safrs, flask_sqlalchemy, os
from safrs import jsonapi_attr
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import relationship
from sqlalchemy.orm import Mapped
from sqlalchemy.sql.sqltypes import NullType
from typing import List

db = SQLAlchemy() 
Base = declarative_base()  # type: flask_sqlalchemy.model.DefaultMeta
metadata = Base.metadata

#NullType = db.String  # datatype fixup
#TIMESTAMP= db.TIMESTAMP

from sqlalchemy.dialects.sqlite import *

if os.getenv('APILOGICPROJECT_NO_FLASK') is None or os.getenv('APILOGICPROJECT_NO_FLASK') == 'None':
    Base = SAFRSBaseX   # enables rules to be used outside of Flask, e.g., test data loading
else:
    Base = TestBase     # ensure proper types, so rules work for data loading
    print('*** Models.py Using TestBase ***')



class Customer(Base):  # type: ignore
    __tablename__ = 'customer'
    _s_collection_name = 'Customer'  # type: ignore

    id = Column(Integer, primary_key=True)
    name = Column(String)
    balance : DECIMAL = Column(DECIMAL)
    credit_limit : DECIMAL = Column(DECIMAL)
    email = Column(String)
    email_opt_out = Column(Boolean)

    # parent relationships (access parent)

    # child relationships (access children)
    OrderList : Mapped[List["Order"]] = relationship(back_populates="customer")



class FulfillmentState(Base):  # type: ignore
    __tablename__ = 'fulfillment_state'
    _s_collection_name = 'FulfillmentState'  # type: ignore

    name = Column(Text, primary_key=True)
    allow_client_generated_ids = True

    # parent relationships (access parent)

    # child relationships (access children)
    FulfillmentTransitionList : Mapped[List["FulfillmentTransition"]] = relationship(foreign_keys='[FulfillmentTransition.from_state]', back_populates="fulfillment_state")
    FulfillmentTransitionList1 : Mapped[List["FulfillmentTransition"]] = relationship(foreign_keys='[FulfillmentTransition.to_state]', back_populates="fulfillment_state1")
    OrderList : Mapped[List["Order"]] = relationship(back_populates="fulfillment_state")



class PaymentState(Base):  # type: ignore
    __tablename__ = 'payment_state'
    _s_collection_name = 'PaymentState'  # type: ignore

    name = Column(Text, primary_key=True)
    allow_client_generated_ids = True

    # parent relationships (access parent)

    # child relationships (access children)
    OrderList : Mapped[List["Order"]] = relationship(back_populates="payment_state")
    PaymentTransitionList : Mapped[List["PaymentTransition"]] = relationship(foreign_keys='[PaymentTransition.from_state]', back_populates="payment_state")
    PaymentTransitionList1 : Mapped[List["PaymentTransition"]] = relationship(foreign_keys='[PaymentTransition.to_state]', back_populates="payment_state1")



class Product(Base):  # type: ignore
    __tablename__ = 'product'
    _s_collection_name = 'Product'  # type: ignore

    id = Column(Integer, primary_key=True)
    name = Column(String)
    count_suppliers = Column(Integer)
    unit_price : DECIMAL = Column(DECIMAL)
    is_green = Column(Boolean, default=False)

    # parent relationships (access parent)

    # child relationships (access children)
    ProductSupplierList : Mapped[List["ProductSupplier"]] = relationship(back_populates="product")
    ItemList : Mapped[List["Item"]] = relationship(back_populates="product")



class Supplier(Base):  # type: ignore
    __tablename__ = 'supplier'
    _s_collection_name = 'Supplier'  # type: ignore

    id = Column(Integer, primary_key=True)
    name = Column(String)
    contact_name = Column(String)
    phone = Column(String)
    email = Column(String)
    region = Column(String)

    # parent relationships (access parent)

    # child relationships (access children)
    ProductSupplierList : Mapped[List["ProductSupplier"]] = relationship(back_populates="supplier")



class SysConfig(Base):  # type: ignore
    __tablename__ = 'sys_config'
    _s_collection_name = 'SysConfig'  # type: ignore

    id = Column(Integer, primary_key=True)
    name = Column(Text, server_default=text("'system'"))
    discount_review_quantity = Column(Integer, server_default=text("10"))
    green_discount_percent = Column(Numeric(7, 4), server_default=text("10"))

    # parent relationships (access parent)

    # child relationships (access children)



class FulfillmentTransition(Base):  # type: ignore
    __tablename__ = 'fulfillment_transition'
    _s_collection_name = 'FulfillmentTransition'  # type: ignore

    id = Column(Integer, primary_key=True)
    from_state = Column(ForeignKey('fulfillment_state.name'))
    action = Column(Text)
    to_state = Column(ForeignKey('fulfillment_state.name'), nullable=False)
    condition = Column(Text)

    # parent relationships (access parent)
    fulfillment_state : Mapped["FulfillmentState"] = relationship(foreign_keys='[FulfillmentTransition.from_state]', back_populates=("FulfillmentTransitionList"))
    fulfillment_state1 : Mapped["FulfillmentState"] = relationship(foreign_keys='[FulfillmentTransition.to_state]', back_populates=("FulfillmentTransitionList1"))

    # child relationships (access children)



class Order(Base):  # type: ignore
    __tablename__ = 'order'
    _s_collection_name = 'Order'  # type: ignore

    id = Column(Integer, primary_key=True)
    notes = Column(String)
    customer_id = Column(ForeignKey('customer.id'), nullable=False)
    CreatedOn = Column(Date)
    date_shipped = Column(Date)
    amount_total : DECIMAL = Column(DECIMAL)
    fulfillment_status = Column(ForeignKey('fulfillment_state.name'), server_default=text("'Started'"))
    payment_status = Column(ForeignKey('payment_state.name'), server_default=text("'Unpaid'"))
    submitted_on = Column(DateTime)
    discount_approved = Column(Boolean, default=False)
    approved_by = Column(Text)
    approved_on = Column(DateTime)
    item_count = Column(Integer, server_default=text("0"))
    green_quantity = Column(Integer, server_default=text("0"))

    # parent relationships (access parent)
    customer : Mapped["Customer"] = relationship(back_populates=("OrderList"))
    fulfillment_state : Mapped["FulfillmentState"] = relationship(back_populates=("OrderList"))
    payment_state : Mapped["PaymentState"] = relationship(back_populates=("OrderList"))

    # child relationships (access children)
    ItemList : Mapped[List["Item"]] = relationship(back_populates="order")



class PaymentTransition(Base):  # type: ignore
    __tablename__ = 'payment_transition'
    _s_collection_name = 'PaymentTransition'  # type: ignore

    id = Column(Integer, primary_key=True)
    from_state = Column(ForeignKey('payment_state.name'))
    action = Column(Text)
    to_state = Column(ForeignKey('payment_state.name'), nullable=False)
    condition = Column(Text)

    # parent relationships (access parent)
    payment_state : Mapped["PaymentState"] = relationship(foreign_keys='[PaymentTransition.from_state]', back_populates=("PaymentTransitionList"))
    payment_state1 : Mapped["PaymentState"] = relationship(foreign_keys='[PaymentTransition.to_state]', back_populates=("PaymentTransitionList1"))

    # child relationships (access children)



class ProductSupplier(Base):  # type: ignore
    __tablename__ = 'product_supplier'
    _s_collection_name = 'ProductSupplier'  # type: ignore

    id = Column(Integer, primary_key=True)
    product_id = Column(ForeignKey('product.id'))
    supplier_id = Column(ForeignKey('supplier.id'))
    supplier_part_number = Column(String)
    unit_cost : DECIMAL = Column(DECIMAL)
    lead_time_days = Column(Integer)

    # parent relationships (access parent)
    product : Mapped["Product"] = relationship(back_populates=("ProductSupplierList"))
    supplier : Mapped["Supplier"] = relationship(back_populates=("ProductSupplierList"))

    # child relationships (access children)



class Item(Base):  # type: ignore
    __tablename__ = 'item'
    _s_collection_name = 'Item'  # type: ignore

    id = Column(Integer, primary_key=True)
    order_id = Column(ForeignKey('order.id'))
    product_id = Column(ForeignKey('product.id'), nullable=False)
    quantity = Column(Integer, nullable=False)
    amount : DECIMAL = Column(DECIMAL)
    unit_price : DECIMAL = Column(DECIMAL)
    is_green = Column(Boolean, default=False)
    discount_percent = Column(Numeric(7, 4), server_default=text("0"))

    # parent relationships (access parent)
    order : Mapped["Order"] = relationship(back_populates=("ItemList"))
    product : Mapped["Product"] = relationship(back_populates=("ItemList"))

    # child relationships (access children)
