# coding: utf-8
from sqlalchemy import DECIMAL, DateTime  # API Logic Server GenAI assist
from sqlalchemy import Boolean, CHAR, Column, DECIMAL, Date, DateTime, ForeignKey, ForeignKeyConstraint, Index, Integer, String, Text, text
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base

########################################################################################################################
# Classes describing database for SqlAlchemy ORM, initially created by schema introspection.
#
# Alter this file per your database maintenance policy
#    See https://apilogicserver.github.io/Docs/Project-Rebuild/#rebuilding
#
# Created:  December 15, 2026 17:26:08
# Database: sqlite:////Users/val/dev/genai-logic/ApiLogicServer-dev/build_and_test/genai-logic/customs_desk/database/db.sqlite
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



class MASTERCODE(Base):  # type: ignore
    __tablename__ = 'MASTER_CODE'
    _s_collection_name = 'MASTERCODE'  # type: ignore

    LIST_NM = Column(String(30), primary_key=True, nullable=False)
    CODE_VAL = Column(String(10), primary_key=True, nullable=False)
    CODE_DESC = Column(String(80))
    ACTIVE_FLG = Column(String(1), server_default=text("'Y'"))
    allow_client_generated_ids = True

    # parent relationships (access parent)

    # child relationships (access children)
    CUSTDECLList : Mapped[List["CUSTDECL"]] = relationship(back_populates="MASTER_CODE")



class AuthorityResponseMsg(Base):  # type: ignore
    __tablename__ = 'authority_response_msg'
    _s_collection_name = 'AuthorityResponseMsg'  # type: ignore

    id = Column(Integer, primary_key=True)
    received_at = Column(DateTime)
    payload = Column(Text, nullable=False)
    is_processed = Column(Boolean, default=False)
    error_text = Column(Text)

    # parent relationships (access parent)

    # child relationships (access children)



class SysConfig(Base):  # type: ignore
    __tablename__ = 'sys_config'
    _s_collection_name = 'SysConfig'  # type: ignore

    id = Column(Integer, primary_key=True)
    name = Column(String(40))
    notes = Column(String(200))
    timeout_hours = Column(Integer, server_default=text("4"))
    value_tolerance_pct : DECIMAL = Column(DECIMAL(5, 2), server_default=text("10"))
    default_user_id = Column(String(20), server_default=text("'SYSTEM'"))

    # parent relationships (access parent)

    # child relationships (access children)



class SysDeclStatusState(Base):  # type: ignore
    __tablename__ = 'sys_decl_status_state'
    _s_collection_name = 'SysDeclStatusState'  # type: ignore

    name = Column(String(10), primary_key=True)
    description = Column(String(80))
    allow_client_generated_ids = True

    # parent relationships (access parent)

    # child relationships (access children)
    SysDeclStatusTransitionList : Mapped[List["SysDeclStatusTransition"]] = relationship(foreign_keys='[SysDeclStatusTransition.from_state]', back_populates="sys_decl_status_state")
    SysDeclStatusTransitionList1 : Mapped[List["SysDeclStatusTransition"]] = relationship(foreign_keys='[SysDeclStatusTransition.to_state]', back_populates="sys_decl_status_state1")



class CUSTDECL(Base):  # type: ignore
    __tablename__ = 'CUST_DECL'
    _s_collection_name = 'CUSTDECL'  # type: ignore
    __table_args__ = (
        ForeignKeyConstraint(['STATUS_LIST_NM', 'STATUS_CD'], ['MASTER_CODE.LIST_NM', 'MASTER_CODE.CODE_VAL']),
        Index('ix_CUST_DECL_STATUS_LIST_NM_STATUS_CD', 'STATUS_LIST_NM', 'STATUS_CD')
    )

    DECL_OID = Column(String(32), primary_key=True)
    SHIPMENT_NBR = Column(String(20), nullable=False)
    STATUS_LIST_NM = Column(String(30), server_default=text("'DECL_STATUS'"))
    STATUS_CD = Column(String(10), server_default=text("'DRFT'"))
    STATUS_DESC = Column(String(80))
    AGENCY_CD = Column(String(10))
    ENTRY_PORT_CD = Column(String(10))
    DECLARED_VALUE_AMT : DECIMAL = Column(DECIMAL(15, 2))
    LINE_TOTAL_AMT : DECIMAL = Column(DECIMAL(15, 2), server_default=text("0"))
    LINE_CNT = Column(Integer, server_default=text("0"))
    REMARKS_TXT = Column(String(400))
    CLONED_FROM_OID = Column(ForeignKey('CUST_DECL.DECL_OID'), index=True)
    SUBMIT_TMSTP = Column(DateTime)
    RELEASE_DT = Column(Date)
    LAST_UPDT_USER_ID = Column(String(20))
    LAST_UPDT_TMSTP = Column(DateTime)
    PARTY_CNT = Column(Integer, server_default=text("0"))
    IMPORTER_CNT = Column(Integer, server_default=text("0"))
    VENDOR_CNT = Column(Integer, server_default=text("0"))
    IMPORTER_ADDR_MISSING_CNT = Column(Integer, server_default=text("0"))
    IMPORTER_EMAIL_MISSING_CNT = Column(Integer, server_default=text("0"))
    LINE_NO_ORIGIN_CNT = Column(Integer, server_default=text("0"))
    LINE_NO_HS_CNT = Column(Integer, server_default=text("0"))
    allow_client_generated_ids = True

    # parent relationships (access parent)
    CLONED_FROM_O : Mapped["CUSTDECL"] = relationship(remote_side=[DECL_OID], back_populates=("CUSTDECLList"))
    MASTER_CODE : Mapped["MASTERCODE"] = relationship(back_populates=("CUSTDECLList"))

    # child relationships (access children)
    CUSTDECLList : Mapped[List["CUSTDECL"]] = relationship(back_populates="CLONED_FROM_O")
    AUTHRESPONSEList : Mapped[List["AUTHRESPONSE"]] = relationship(back_populates="DECL_O")
    CUSTDECLACTIVITYList : Mapped[List["CUSTDECLACTIVITY"]] = relationship(back_populates="DECL_O")
    CUSTDECLLINEList : Mapped[List["CUSTDECLLINE"]] = relationship(back_populates="DECL_O")
    CUSTDECLPARTYList : Mapped[List["CUSTDECLPARTY"]] = relationship(back_populates="DECL_O")



class SysDeclStatusTransition(Base):  # type: ignore
    __tablename__ = 'sys_decl_status_transition'
    _s_collection_name = 'SysDeclStatusTransition'  # type: ignore

    id = Column(Integer, primary_key=True)
    from_state = Column(ForeignKey('sys_decl_status_state.name'))
    action = Column(String(20))
    to_state = Column(ForeignKey('sys_decl_status_state.name'), nullable=False)
    condition = Column(String(20))

    # parent relationships (access parent)
    sys_decl_status_state : Mapped["SysDeclStatusState"] = relationship(foreign_keys='[SysDeclStatusTransition.from_state]', back_populates=("SysDeclStatusTransitionList"))
    sys_decl_status_state1 : Mapped["SysDeclStatusState"] = relationship(foreign_keys='[SysDeclStatusTransition.to_state]', back_populates=("SysDeclStatusTransitionList1"))

    # child relationships (access children)



class AUTHRESPONSE(Base):  # type: ignore
    __tablename__ = 'AUTH_RESPONSE'
    _s_collection_name = 'AUTHRESPONSE'  # type: ignore

    RESP_OID = Column(String(32), primary_key=True)
    DECL_OID = Column(ForeignKey('CUST_DECL.DECL_OID'), nullable=False, index=True)
    RESP_CD = Column(String(4))
    RESP_MSG_TXT = Column(String(400))
    RESP_TMSTP = Column(DateTime)
    allow_client_generated_ids = True

    # parent relationships (access parent)
    DECL_O : Mapped["CUSTDECL"] = relationship(back_populates=("AUTHRESPONSEList"))

    # child relationships (access children)



class CUSTDECLACTIVITY(Base):  # type: ignore
    __tablename__ = 'CUST_DECL_ACTIVITY'
    _s_collection_name = 'CUSTDECLACTIVITY'  # type: ignore

    ACT_OID = Column(String(32), primary_key=True)
    DECL_OID = Column(ForeignKey('CUST_DECL.DECL_OID'), nullable=False, index=True)
    ACT_TYPE_CD = Column(String(10))
    OLD_STATUS_CD = Column(String(10))
    NEW_STATUS_CD = Column(String(10))
    ACT_DESC = Column(String(200))
    USER_ID = Column(String(20))
    ACT_TMSTP = Column(DateTime)
    allow_client_generated_ids = True

    # parent relationships (access parent)
    DECL_O : Mapped["CUSTDECL"] = relationship(back_populates=("CUSTDECLACTIVITYList"))

    # child relationships (access children)



class CUSTDECLLINE(Base):  # type: ignore
    __tablename__ = 'CUST_DECL_LINE'
    _s_collection_name = 'CUSTDECLLINE'  # type: ignore

    LINE_OID = Column(String(32), primary_key=True)
    DECL_OID = Column(ForeignKey('CUST_DECL.DECL_OID'), nullable=False, index=True)
    LINE_NBR = Column(Integer)
    HS_CD = Column(String(12))
    ORIGIN_CTRY_CD = Column(String(2))
    QTY = Column(Integer)
    UNIT_VALUE_AMT : DECIMAL = Column(DECIMAL(15, 2))
    LINE_VALUE_AMT : DECIMAL = Column(DECIMAL(15, 2))
    allow_client_generated_ids = True

    # parent relationships (access parent)
    DECL_O : Mapped["CUSTDECL"] = relationship(back_populates=("CUSTDECLLINEList"))

    # child relationships (access children)



class CUSTDECLPARTY(Base):  # type: ignore
    __tablename__ = 'CUST_DECL_PARTY'
    _s_collection_name = 'CUSTDECLPARTY'  # type: ignore

    PARTY_OID = Column(String(32), primary_key=True)
    DECL_OID = Column(ForeignKey('CUST_DECL.DECL_OID'), nullable=False, index=True)
    PARTY_TYPE_CD = Column(String(2))
    PARTY_NM = Column(String(80))
    ADDR_LINE1_TXT = Column(String(80))
    CITY_NM = Column(String(40))
    CTRY_CD = Column(String(2))
    PROV_CD = Column(String(3))
    POSTAL_CD = Column(String(10))
    EMAIL_ADDR = Column(String(80))
    allow_client_generated_ids = True

    # parent relationships (access parent)
    DECL_O : Mapped["CUSTDECL"] = relationship(back_populates=("CUSTDECLPARTYList"))

    # child relationships (access children)
