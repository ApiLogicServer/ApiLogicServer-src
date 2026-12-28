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
# Created:  December 23, 2026 14:56:25
# Database: sqlite:////Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/basic_demo_process/database/db.sqlite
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
    approval_threshold = Column(Numeric(15, 2), server_default=text("1000"))
    approval_respond_days = Column(Integer, server_default=text("2"))
    escalation_respond_days = Column(Integer, server_default=text("2"))
    approval_role = Column(Text, server_default=text("'sales_manager'"))
    escalation_role = Column(Text, server_default=text("'sales_director'"))
    fulfillment_role = Column(Text, server_default=text("'warehouse'"))

    # parent relationships (access parent)

    # child relationships (access children)



class SysOrderApprovalState(Base):  # type: ignore
    __tablename__ = 'sys_order_approval_state'
    _s_collection_name = 'SysOrderApprovalState'  # type: ignore

    name = Column(Text, primary_key=True)
    allow_client_generated_ids = True

    # parent relationships (access parent)

    # child relationships (access children)
    SysOrderApprovalTransitionList : Mapped[List["SysOrderApprovalTransition"]] = relationship(foreign_keys='[SysOrderApprovalTransition.from_state]', back_populates="sys_order_approval_state")
    SysOrderApprovalTransitionList1 : Mapped[List["SysOrderApprovalTransition"]] = relationship(foreign_keys='[SysOrderApprovalTransition.to_state]', back_populates="sys_order_approval_state1")
    SysTaskOrderApprovalList : Mapped[List["SysTaskOrderApproval"]] = relationship(back_populates="sys_order_approval_state")



class SysOrderFulfillmentState(Base):  # type: ignore
    __tablename__ = 'sys_order_fulfillment_state'
    _s_collection_name = 'SysOrderFulfillmentState'  # type: ignore

    name = Column(Text, primary_key=True)
    allow_client_generated_ids = True

    # parent relationships (access parent)

    # child relationships (access children)
    SysOrderFulfillmentTransitionList : Mapped[List["SysOrderFulfillmentTransition"]] = relationship(foreign_keys='[SysOrderFulfillmentTransition.from_state]', back_populates="sys_order_fulfillment_state")
    SysOrderFulfillmentTransitionList1 : Mapped[List["SysOrderFulfillmentTransition"]] = relationship(foreign_keys='[SysOrderFulfillmentTransition.to_state]', back_populates="sys_order_fulfillment_state1")
    SysTaskOrderFulfillmentList : Mapped[List["SysTaskOrderFulfillment"]] = relationship(back_populates="sys_order_fulfillment_state")



class SysOrderStatusState(Base):  # type: ignore
    __tablename__ = 'sys_order_status_state'
    _s_collection_name = 'SysOrderStatusState'  # type: ignore

    name = Column(Text, primary_key=True)
    allow_client_generated_ids = True

    # parent relationships (access parent)

    # child relationships (access children)
    OrderList : Mapped[List["Order"]] = relationship(back_populates="sys_order_status_state")
    SysOrderStatusTransitionList : Mapped[List["SysOrderStatusTransition"]] = relationship(foreign_keys='[SysOrderStatusTransition.from_state]', back_populates="sys_order_status_state")
    SysOrderStatusTransitionList1 : Mapped[List["SysOrderStatusTransition"]] = relationship(foreign_keys='[SysOrderStatusTransition.to_state]', back_populates="sys_order_status_state1")



class Order(Base):  # type: ignore
    __tablename__ = 'order'
    _s_collection_name = 'Order'  # type: ignore

    id = Column(Integer, primary_key=True)
    notes = Column(String)
    customer_id = Column(ForeignKey('customer.id'), nullable=False)
    CreatedOn = Column(Date)
    date_shipped = Column(Date)
    amount_total : DECIMAL = Column(DECIMAL)
    order_status = Column(ForeignKey('sys_order_status_state.name'), server_default=text("'Started'"))
    item_count = Column(Integer, server_default=text("0"))

    # parent relationships (access parent)
    customer : Mapped["Customer"] = relationship(back_populates=("OrderList"))
    sys_order_status_state : Mapped["SysOrderStatusState"] = relationship(back_populates=("OrderList"))

    # child relationships (access children)
    ItemList : Mapped[List["Item"]] = relationship(back_populates="order")
    SysTaskOrderApprovalList : Mapped[List["SysTaskOrderApproval"]] = relationship(back_populates="order")
    SysTaskOrderFulfillmentList : Mapped[List["SysTaskOrderFulfillment"]] = relationship(back_populates="order")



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



class SysOrderApprovalTransition(Base):  # type: ignore
    __tablename__ = 'sys_order_approval_transition'
    _s_collection_name = 'SysOrderApprovalTransition'  # type: ignore

    id = Column(Integer, primary_key=True)
    from_state = Column(ForeignKey('sys_order_approval_state.name'))
    action = Column(Text)
    to_state = Column(ForeignKey('sys_order_approval_state.name'), nullable=False)
    condition = Column(Text)

    # parent relationships (access parent)
    sys_order_approval_state : Mapped["SysOrderApprovalState"] = relationship(foreign_keys='[SysOrderApprovalTransition.from_state]', back_populates=("SysOrderApprovalTransitionList"))
    sys_order_approval_state1 : Mapped["SysOrderApprovalState"] = relationship(foreign_keys='[SysOrderApprovalTransition.to_state]', back_populates=("SysOrderApprovalTransitionList1"))

    # child relationships (access children)



class SysOrderFulfillmentTransition(Base):  # type: ignore
    __tablename__ = 'sys_order_fulfillment_transition'
    _s_collection_name = 'SysOrderFulfillmentTransition'  # type: ignore

    id = Column(Integer, primary_key=True)
    from_state = Column(ForeignKey('sys_order_fulfillment_state.name'))
    action = Column(Text)
    to_state = Column(ForeignKey('sys_order_fulfillment_state.name'), nullable=False)
    condition = Column(Text)

    # parent relationships (access parent)
    sys_order_fulfillment_state : Mapped["SysOrderFulfillmentState"] = relationship(foreign_keys='[SysOrderFulfillmentTransition.from_state]', back_populates=("SysOrderFulfillmentTransitionList"))
    sys_order_fulfillment_state1 : Mapped["SysOrderFulfillmentState"] = relationship(foreign_keys='[SysOrderFulfillmentTransition.to_state]', back_populates=("SysOrderFulfillmentTransitionList1"))

    # child relationships (access children)



class SysOrderStatusTransition(Base):  # type: ignore
    __tablename__ = 'sys_order_status_transition'
    _s_collection_name = 'SysOrderStatusTransition'  # type: ignore

    id = Column(Integer, primary_key=True)
    from_state = Column(ForeignKey('sys_order_status_state.name'))
    action = Column(Text)
    to_state = Column(ForeignKey('sys_order_status_state.name'), nullable=False)
    condition = Column(Text)

    # parent relationships (access parent)
    sys_order_status_state : Mapped["SysOrderStatusState"] = relationship(foreign_keys='[SysOrderStatusTransition.from_state]', back_populates=("SysOrderStatusTransitionList"))
    sys_order_status_state1 : Mapped["SysOrderStatusState"] = relationship(foreign_keys='[SysOrderStatusTransition.to_state]', back_populates=("SysOrderStatusTransitionList1"))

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

    # parent relationships (access parent)
    order : Mapped["Order"] = relationship(back_populates=("ItemList"))
    product : Mapped["Product"] = relationship(back_populates=("ItemList"))

    # child relationships (access children)



class SysOutbox(Base):  # type: ignore
    __tablename__ = 'sys_outbox'
    _s_collection_name = 'SysOutbox'  # type: ignore

    id = Column(Integer, primary_key=True)
    topic = Column(Text, nullable=False)
    message_key = Column(Text)
    payload = Column(Text, nullable=False)
    status = Column(Text, server_default=text("'Pending'"), nullable=False)
    created_on = Column(DateTime, nullable=False)
    claimed_on = Column(DateTime)
    sent_on = Column(DateTime)
    attempts = Column(Integer, server_default=text("0"), nullable=False)
    last_error = Column(Text)

    # parent relationships (access parent)

    # child relationships (access children)



class SysTaskOrderApproval(Base):  # type: ignore
    __tablename__ = 'sys_task_order_approval'
    _s_collection_name = 'SysTaskOrderApproval'  # type: ignore

    id = Column(Integer, primary_key=True)
    order_id = Column(ForeignKey('order.id'), nullable=False)
    task_status = Column(ForeignKey('sys_order_approval_state.name'), server_default=text("'Queued'"))
    assigned_role = Column(Text)
    claimed_by = Column(Text)
    claimed_on = Column(DateTime)
    respond_by = Column(DateTime)
    escalated_on = Column(DateTime)
    reason = Column(Text)
    created_by = Column(Text)
    created_on = Column(DateTime)
    created_amount_total = Column(Numeric(15, 2))
    decided_by = Column(Text)
    decided_on = Column(DateTime)
    decided_amount_total = Column(Numeric(15, 2))
    decision_comment = Column(Text)

    # parent relationships (access parent)
    order : Mapped["Order"] = relationship(back_populates=("SysTaskOrderApprovalList"))
    sys_order_approval_state : Mapped["SysOrderApprovalState"] = relationship(back_populates=("SysTaskOrderApprovalList"))

    # child relationships (access children)



class SysTaskOrderFulfillment(Base):  # type: ignore
    __tablename__ = 'sys_task_order_fulfillment'
    _s_collection_name = 'SysTaskOrderFulfillment'  # type: ignore

    id = Column(Integer, primary_key=True)
    order_id = Column(ForeignKey('order.id'), nullable=False)
    task_status = Column(ForeignKey('sys_order_fulfillment_state.name'), server_default=text("'Queued'"))
    assigned_role = Column(Text)
    claimed_by = Column(Text)
    claimed_on = Column(DateTime)
    reason = Column(Text)
    created_by = Column(Text)
    created_on = Column(DateTime)
    decided_by = Column(Text)
    decided_on = Column(DateTime)

    # parent relationships (access parent)
    order : Mapped["Order"] = relationship(back_populates=("SysTaskOrderFulfillmentList"))
    sys_order_fulfillment_state : Mapped["SysOrderFulfillmentState"] = relationship(back_populates=("SysTaskOrderFulfillmentList"))

    # child relationships (access children)
