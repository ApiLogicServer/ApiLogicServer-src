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
# Created:  December 27, 2026 22:26:15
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



class SysApprovalTaskState(Base):  # type: ignore
    __tablename__ = 'sys_approval_task_state'
    _s_collection_name = 'SysApprovalTaskState'  # type: ignore

    name = Column(Text, primary_key=True)
    allow_client_generated_ids = True

    # parent relationships (access parent)

    # child relationships (access children)
    SysApprovalTaskTransitionList : Mapped[List["SysApprovalTaskTransition"]] = relationship(foreign_keys='[SysApprovalTaskTransition.from_state]', back_populates="sys_approval_task_state")
    SysApprovalTaskTransitionList1 : Mapped[List["SysApprovalTaskTransition"]] = relationship(foreign_keys='[SysApprovalTaskTransition.to_state]', back_populates="sys_approval_task_state1")
    SysTaskOrderApprovalList : Mapped[List["SysTaskOrderApproval"]] = relationship(back_populates="sys_approval_task_state")



class SysConfig(Base):  # type: ignore
    __tablename__ = 'sys_config'
    _s_collection_name = 'SysConfig'  # type: ignore

    id = Column(Integer, primary_key=True)
    name = Column(Text)
    approval_threshold = Column(Numeric(15, 2), server_default=text("1000"))
    approval_respond_days = Column(Integer, server_default=text("2"))
    escalation_respond_days = Column(Integer, server_default=text("2"))
    approver_role = Column(Text, server_default=text("'sales_manager'"))
    escalation_role = Column(Text, server_default=text("'sales_director'"))
    fulfillment_role = Column(Text, server_default=text("'warehouse'"))

    # parent relationships (access parent)

    # child relationships (access children)



class SysFulfillmentTaskState(Base):  # type: ignore
    __tablename__ = 'sys_fulfillment_task_state'
    _s_collection_name = 'SysFulfillmentTaskState'  # type: ignore

    name = Column(Text, primary_key=True)
    allow_client_generated_ids = True

    # parent relationships (access parent)

    # child relationships (access children)
    SysFulfillmentTaskTransitionList : Mapped[List["SysFulfillmentTaskTransition"]] = relationship(foreign_keys='[SysFulfillmentTaskTransition.from_state]', back_populates="sys_fulfillment_task_state")
    SysFulfillmentTaskTransitionList1 : Mapped[List["SysFulfillmentTaskTransition"]] = relationship(foreign_keys='[SysFulfillmentTaskTransition.to_state]', back_populates="sys_fulfillment_task_state1")
    SysTaskOrderFulfillmentList : Mapped[List["SysTaskOrderFulfillment"]] = relationship(back_populates="sys_fulfillment_task_state")



class SysOrderState(Base):  # type: ignore
    __tablename__ = 'sys_order_state'
    _s_collection_name = 'SysOrderState'  # type: ignore

    name = Column(Text, primary_key=True)
    allow_client_generated_ids = True

    # parent relationships (access parent)

    # child relationships (access children)
    OrderList : Mapped[List["Order"]] = relationship(back_populates="sys_order_state")
    SysOrderTransitionList : Mapped[List["SysOrderTransition"]] = relationship(foreign_keys='[SysOrderTransition.from_state]', back_populates="sys_order_state")
    SysOrderTransitionList1 : Mapped[List["SysOrderTransition"]] = relationship(foreign_keys='[SysOrderTransition.to_state]', back_populates="sys_order_state1")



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



class Order(Base):  # type: ignore
    __tablename__ = 'order'
    _s_collection_name = 'Order'  # type: ignore

    id = Column(Integer, primary_key=True)
    notes = Column(String)
    customer_id = Column(ForeignKey('customer.id'), nullable=False)
    CreatedOn = Column(Date)
    date_shipped = Column(Date)
    amount_total : DECIMAL = Column(DECIMAL)
    order_status = Column(ForeignKey('sys_order_state.name'), server_default=text("'Started'"))
    item_count = Column(Integer, server_default=text("0"))
    created_by : str = Column(String)

    # parent relationships (access parent)
    customer : Mapped["Customer"] = relationship(back_populates=("OrderList"))
    sys_order_state : Mapped["SysOrderState"] = relationship(back_populates=("OrderList"))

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



class SysApprovalTaskTransition(Base):  # type: ignore
    __tablename__ = 'sys_approval_task_transition'
    _s_collection_name = 'SysApprovalTaskTransition'  # type: ignore

    id = Column(Integer, primary_key=True)
    from_state = Column(ForeignKey('sys_approval_task_state.name'))
    action = Column(Text)
    to_state = Column(ForeignKey('sys_approval_task_state.name'), nullable=False)
    condition = Column(Text)

    # parent relationships (access parent)
    sys_approval_task_state : Mapped["SysApprovalTaskState"] = relationship(foreign_keys='[SysApprovalTaskTransition.from_state]', back_populates=("SysApprovalTaskTransitionList"))
    sys_approval_task_state1 : Mapped["SysApprovalTaskState"] = relationship(foreign_keys='[SysApprovalTaskTransition.to_state]', back_populates=("SysApprovalTaskTransitionList1"))

    # child relationships (access children)



class SysFulfillmentTaskTransition(Base):  # type: ignore
    __tablename__ = 'sys_fulfillment_task_transition'
    _s_collection_name = 'SysFulfillmentTaskTransition'  # type: ignore

    id = Column(Integer, primary_key=True)
    from_state = Column(ForeignKey('sys_fulfillment_task_state.name'))
    action = Column(Text)
    to_state = Column(ForeignKey('sys_fulfillment_task_state.name'), nullable=False)
    condition = Column(Text)

    # parent relationships (access parent)
    sys_fulfillment_task_state : Mapped["SysFulfillmentTaskState"] = relationship(foreign_keys='[SysFulfillmentTaskTransition.from_state]', back_populates=("SysFulfillmentTaskTransitionList"))
    sys_fulfillment_task_state1 : Mapped["SysFulfillmentTaskState"] = relationship(foreign_keys='[SysFulfillmentTaskTransition.to_state]', back_populates=("SysFulfillmentTaskTransitionList1"))

    # child relationships (access children)



class SysOrderTransition(Base):  # type: ignore
    __tablename__ = 'sys_order_transition'
    _s_collection_name = 'SysOrderTransition'  # type: ignore

    id = Column(Integer, primary_key=True)
    from_state = Column(ForeignKey('sys_order_state.name'))
    action = Column(Text)
    to_state = Column(ForeignKey('sys_order_state.name'), nullable=False)
    condition = Column(Text)

    # parent relationships (access parent)
    sys_order_state : Mapped["SysOrderState"] = relationship(foreign_keys='[SysOrderTransition.from_state]', back_populates=("SysOrderTransitionList"))
    sys_order_state1 : Mapped["SysOrderState"] = relationship(foreign_keys='[SysOrderTransition.to_state]', back_populates=("SysOrderTransitionList1"))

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



class SysTaskOrderApproval(Base):  # type: ignore
    __tablename__ = 'sys_task_order_approval'
    _s_collection_name = 'SysTaskOrderApproval'  # type: ignore

    id = Column(Integer, primary_key=True)
    order_id = Column(ForeignKey('order.id'), nullable=False)
    task_status = Column(ForeignKey('sys_approval_task_state.name'), server_default=text("'Queued'"))
    assigned_role = Column(Text)
    claimed_by = Column(Text)
    claimed_on = Column(DateTime)
    respond_by = Column(DateTime)
    escalated_on = Column(DateTime)
    created_by = Column(Text)
    created_on = Column(DateTime)
    reason = Column(Text)
    created_amount_total = Column(Numeric(15, 2))
    decided_by = Column(Text)
    decided_on = Column(DateTime)
    decided_amount_total = Column(Numeric(15, 2))
    decision_comment = Column(Text)

    # parent relationships (access parent)
    order : Mapped["Order"] = relationship(back_populates=("SysTaskOrderApprovalList"))
    sys_approval_task_state : Mapped["SysApprovalTaskState"] = relationship(back_populates=("SysTaskOrderApprovalList"))

    # child relationships (access children)



class SysTaskOrderFulfillment(Base):  # type: ignore
    __tablename__ = 'sys_task_order_fulfillment'
    _s_collection_name = 'SysTaskOrderFulfillment'  # type: ignore

    id = Column(Integer, primary_key=True)
    order_id = Column(ForeignKey('order.id'), nullable=False)
    task_status = Column(ForeignKey('sys_fulfillment_task_state.name'), server_default=text("'Queued'"))
    assigned_role = Column(Text)
    claimed_by = Column(Text)
    claimed_on = Column(DateTime)
    created_by = Column(Text)
    created_on = Column(DateTime)
    reason = Column(Text)
    created_amount_total = Column(Numeric(15, 2))
    decided_by = Column(Text)
    decided_on = Column(DateTime)
    decision_comment = Column(Text)

    # parent relationships (access parent)
    order : Mapped["Order"] = relationship(back_populates=("SysTaskOrderFulfillmentList"))
    sys_fulfillment_task_state : Mapped["SysFulfillmentTaskState"] = relationship(back_populates=("SysTaskOrderFulfillmentList"))

    # child relationships (access children)
