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
# Created:  December 14, 2026 20:38:08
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



class Product(Base):  # type: ignore
    __tablename__ = 'product'
    _s_collection_name = 'Product'  # type: ignore

    id = Column(Integer, primary_key=True)
    name = Column(String)
    count_suppliers = Column(Integer)
    unit_price : DECIMAL = Column(DECIMAL)
    green = Column(Boolean, default=False)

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



class SysFulfillmentState(Base):  # type: ignore
    __tablename__ = 'sys_fulfillment_state'
    _s_collection_name = 'SysFulfillmentState'  # type: ignore

    name = Column(Text, primary_key=True)
    allow_client_generated_ids = True

    # parent relationships (access parent)

    # child relationships (access children)
    OrderList : Mapped[List["Order"]] = relationship(back_populates="sys_fulfillment_state")
    SysFulfillmentTransitionList : Mapped[List["SysFulfillmentTransition"]] = relationship(foreign_keys='[SysFulfillmentTransition.from_state]', back_populates="sys_fulfillment_state")
    SysFulfillmentTransitionList1 : Mapped[List["SysFulfillmentTransition"]] = relationship(foreign_keys='[SysFulfillmentTransition.to_state]', back_populates="sys_fulfillment_state1")



class SysPaymentState(Base):  # type: ignore
    __tablename__ = 'sys_payment_state'
    _s_collection_name = 'SysPaymentState'  # type: ignore

    name = Column(Text, primary_key=True)
    allow_client_generated_ids = True

    # parent relationships (access parent)

    # child relationships (access children)
    OrderList : Mapped[List["Order"]] = relationship(back_populates="sys_payment_state")
    SysPaymentTransitionList : Mapped[List["SysPaymentTransition"]] = relationship(foreign_keys='[SysPaymentTransition.from_state]', back_populates="sys_payment_state")
    SysPaymentTransitionList1 : Mapped[List["SysPaymentTransition"]] = relationship(foreign_keys='[SysPaymentTransition.to_state]', back_populates="sys_payment_state1")



class Order(Base):  # type: ignore
    __tablename__ = 'order'
    _s_collection_name = 'Order'  # type: ignore

    id = Column(Integer, primary_key=True)
    notes = Column(String)
    customer_id = Column(ForeignKey('customer.id'), nullable=False)
    CreatedOn = Column(Date)
    date_shipped = Column(Date)
    amount_total : DECIMAL = Column(DECIMAL)
    fulfillment_status = Column(ForeignKey('sys_fulfillment_state.name'), server_default=text("'Started'"))
    payment_status = Column(ForeignKey('sys_payment_state.name'), server_default=text("'Unpaid'"))
    item_count = Column(Integer, server_default=text("0"))
    green_quantity = Column(Integer, server_default=text("0"))
    date_submitted = Column(DateTime)
    approved_by = Column(String)
    date_approved = Column(DateTime)
    discount_percent = Column(Numeric(7, 4), server_default=text("0"))

    # parent relationships (access parent)
    customer : Mapped["Customer"] = relationship(back_populates=("OrderList"))
    sys_fulfillment_state : Mapped["SysFulfillmentState"] = relationship(back_populates=("OrderList"))
    sys_payment_state : Mapped["SysPaymentState"] = relationship(back_populates=("OrderList"))

    # child relationships (access children)
    ItemList : Mapped[List["Item"]] = relationship(back_populates="order")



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



class SysFulfillmentTransition(Base):  # type: ignore
    __tablename__ = 'sys_fulfillment_transition'
    _s_collection_name = 'SysFulfillmentTransition'  # type: ignore

    id = Column(Integer, primary_key=True)
    from_state = Column(ForeignKey('sys_fulfillment_state.name'))
    action = Column(Text)
    to_state = Column(ForeignKey('sys_fulfillment_state.name'), nullable=False)
    condition = Column(Text)

    # parent relationships (access parent)
    sys_fulfillment_state : Mapped["SysFulfillmentState"] = relationship(foreign_keys='[SysFulfillmentTransition.from_state]', back_populates=("SysFulfillmentTransitionList"))
    sys_fulfillment_state1 : Mapped["SysFulfillmentState"] = relationship(foreign_keys='[SysFulfillmentTransition.to_state]', back_populates=("SysFulfillmentTransitionList1"))

    # child relationships (access children)



class SysPaymentTransition(Base):  # type: ignore
    __tablename__ = 'sys_payment_transition'
    _s_collection_name = 'SysPaymentTransition'  # type: ignore

    id = Column(Integer, primary_key=True)
    from_state = Column(ForeignKey('sys_payment_state.name'))
    action = Column(Text)
    to_state = Column(ForeignKey('sys_payment_state.name'), nullable=False)
    condition = Column(Text)

    # parent relationships (access parent)
    sys_payment_state : Mapped["SysPaymentState"] = relationship(foreign_keys='[SysPaymentTransition.from_state]', back_populates=("SysPaymentTransitionList"))
    sys_payment_state1 : Mapped["SysPaymentState"] = relationship(foreign_keys='[SysPaymentTransition.to_state]', back_populates=("SysPaymentTransitionList1"))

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
    green = Column(Boolean, default=False)
    discount_percent = Column(Numeric(7, 4), server_default=text("0"))

    # parent relationships (access parent)
    order : Mapped["Order"] = relationship(back_populates=("ItemList"))
    product : Mapped["Product"] = relationship(back_populates=("ItemList"))

    # child relationships (access children)
