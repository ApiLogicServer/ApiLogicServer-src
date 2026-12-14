# coding: utf-8
from sqlalchemy import DECIMAL, DateTime  # API Logic Server GenAI assist
from sqlalchemy import Column, Float, ForeignKey, Integer, Numeric, Text, text
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base

########################################################################################################################
# Classes describing database for SqlAlchemy ORM, initially created by schema introspection.
#
# Alter this file per your database maintenance policy
#    See https://apilogicserver.github.io/Docs/Project-Rebuild/#rebuilding
#
# Created:  December 14, 2026 08:11:24
# Database: sqlite:////Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/demo_form_validation/database/db.sqlite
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



class Declaration(Base):  # type: ignore
    __tablename__ = 'declaration'
    _s_collection_name = 'Declaration'  # type: ignore

    id = Column(Integer, primary_key=True)
    status = Column(Text, server_default=text("'Draft'"))
    entry_location = Column(Text)
    remarks = Column(Text)
    declared_value = Column(Numeric(15, 2))
    amount_total = Column(Numeric(15, 2), server_default=text("0"))
    line_count = Column(Integer, server_default=text("0"))
    copied_from_id = Column(ForeignKey('declaration.id'))
    created_on = Column(Text)

    # parent relationships (access parent)
    copied_from_ : Mapped["Declaration"] = relationship(remote_side=[id], back_populates=("DeclarationList"))

    # child relationships (access children)
    DeclarationList : Mapped[List["Declaration"]] = relationship(back_populates="copied_from_")
    DeclarationAuditList : Mapped[List["DeclarationAudit"]] = relationship(back_populates="declaration")
    DeclarationLineList : Mapped[List["DeclarationLine"]] = relationship(back_populates="declaration")
    PartyList : Mapped[List["Party"]] = relationship(back_populates="declaration")



class SysConfig(Base):  # type: ignore
    __tablename__ = 'sys_config'
    _s_collection_name = 'SysConfig'  # type: ignore

    id = Column(Integer, primary_key=True)
    name = Column(Text, server_default=text("'system'"), nullable=False)
    discount_rate = Column(Float, server_default=text("0.05"))
    tax_rate = Column(Float, server_default=text("0.10"))
    notes = Column(Text)

    # parent relationships (access parent)

    # child relationships (access children)



class DeclarationAudit(Base):  # type: ignore
    __tablename__ = 'declaration_audit'
    _s_collection_name = 'DeclarationAudit'  # type: ignore

    id = Column(Integer, primary_key=True)
    declaration_id = Column(ForeignKey('declaration.id'), nullable=False)
    status = Column(Text)
    declared_value = Column(Numeric(15, 2))
    old_status = Column(Text)
    old_declared_value = Column(Numeric(15, 2))
    changed_on = Column(Text)

    # parent relationships (access parent)
    declaration : Mapped["Declaration"] = relationship(back_populates=("DeclarationAuditList"))

    # child relationships (access children)



class DeclarationLine(Base):  # type: ignore
    __tablename__ = 'declaration_line'
    _s_collection_name = 'DeclarationLine'  # type: ignore

    id = Column(Integer, primary_key=True)
    declaration_id = Column(ForeignKey('declaration.id'), nullable=False)
    description = Column(Text)
    quantity = Column(Integer, server_default=text("1"))
    unit_price = Column(Numeric(15, 2), server_default=text("0"))
    amount = Column(Numeric(15, 2), server_default=text("0"))

    # parent relationships (access parent)
    declaration : Mapped["Declaration"] = relationship(back_populates=("DeclarationLineList"))

    # child relationships (access children)



class Party(Base):  # type: ignore
    __tablename__ = 'party'
    _s_collection_name = 'Party'  # type: ignore

    id = Column(Integer, primary_key=True)
    declaration_id = Column(ForeignKey('declaration.id'), nullable=False)
    role = Column(Text)
    name = Column(Text)
    city = Column(Text)
    country = Column(Text)
    state = Column(Text)
    postal_code = Column(Text)
    fax = Column(Text)
    email = Column(Text)

    # parent relationships (access parent)
    declaration : Mapped["Declaration"] = relationship(back_populates=("PartyList"))

    # child relationships (access children)
