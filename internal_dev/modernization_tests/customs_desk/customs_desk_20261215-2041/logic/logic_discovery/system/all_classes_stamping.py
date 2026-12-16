import datetime
from logic_bank.exec_row_logic.logic_row import LogicRow
from logic_bank.logic_bank import Rule
import api.system.opt_locking.opt_locking as opt_locking
from security.system.authorization import Grant, Security
from config.config import Config
import os
import logging

app_logger = logging.getLogger(__name__)


def _now_for(row, column_name: str):
    """Stamping: now, as a date for a Date column, as a datetime otherwise (e.g. DateTime)."""
    import sqlalchemy
    column = type(row).__table__.columns.get(column_name)
    if column is not None and isinstance(column.type, sqlalchemy.Date) and not isinstance(column.type, sqlalchemy.DateTime):
        return datetime.date.today()
    return datetime.datetime.now()


def current_user_id(session=None) -> str:
    """Stamping: the signed-in user's name, else (security off, a message consumer, a scan) SysConfig.default_user_id."""
    user = Security.current_user_name()
    if user and user != 'public':
        return str(user)[:20]
    from database import models
    return models.SysConfig.current(session).default_user_id or 'SYSTEM'


def declare_logic():
    """Cross-cutting rules applied to every class (optimistic locking, RBAC, stamping)."""

    def handle_all(logic_row: LogicRow):  # #als: DATE / USER STAMPING, OPTIMISTIC LOCKING
        """
        Generic handler - executed for every row update across all classes.

        Provides three cross-cutting services:
        1. Optimistic locking (built-in, always active)
        2. Grant/RBAC permission enforcement (built-in, always active)
        3. Date/User stamping (opt-in: set enable_stamping = True below)

        Date/User Stamping - auto-populates audit fields on insert/update:
          CreatedOn             → set on insert, ONLY IF EMPTY (a supplied date is kept: imports, seeds, partner
                                  dates). A date for a Date column, a datetime for a DateTime column.
                                  CreatedOn is a default, not an audit stamp: a client may supply it. For a
                                  tamper-proof creation time, use a separate always-forced column.
          CreatedOnDay          → set on insert, from CreatedOn ('YYYY-MM-DD'): key for day-total tables
          CreatedOnYearMonth    → set on insert, from CreatedOn ('YYYY-MM'): key for month-total tables
          CreatedBy             → set on insert, always (audit)
          UpdatedOn, UpdatedBy  → set on update, always (audit)
          Any subset works — hasattr() checks before setting each field.
          To activate: change `enable_stamping := False` to `enable_stamping := True`

        THIS CODE IS MEANT TO BE CHANGED (it is in the project, not the product, for that reason). The column names
        above are defaults, not requirements: adapt them to the schema - eg a legacy schema's created / createdby /
        updated / updatedby or CREATED_AT / CREATED_BY. Also adapt the rules (eg fill CreatedBy only when
        empty, as a legacy framework did) and where values come from (the logged-in user, a SysConfig default).
        When creating a project from an existing schema (and in modernization, from the extraction's stamping
        finding), set this up then: turn stamping on and map the names. Do not stamp in each use case's logic file.

        MULTI-TENANT stamping belongs here too: tenant columns (eg client_id, org_id) set on insert,
        only if empty, from the logged-in user's tenant (Security.current_user()), else a SysConfig default for
        development and tests. That is the write side. The read side - each user sees only their tenant's rows - is
        security grants (security/declare_security.py), not this file.

        Args:
            logic_row (LogicRow): from LogicBank - old/new row, state
        """

        if os.getenv("APILOGICPROJECT_NO_FLASK") is not None:
            print("\nall_classes_stamping.py Using TestBase\n")
            return  # enables rules to be used outside of Flask, e.g., test data loading

        if logic_row.is_updated() and logic_row.old_row is not None and logic_row.nest_level == 0:
            opt_locking.opt_lock_patch(logic_row=logic_row)

        Grant.process_updates(logic_row=logic_row)

        did_stamping = False
        if enable_stamping := False:  # #als: change False to True to enable date/user stamping
            row = logic_row.row
            if logic_row.ins_upd_dlt == "ins" and hasattr(row, "CreatedOn") and row.CreatedOn is None:
                row.CreatedOn = _now_for(row, "CreatedOn")
                did_stamping = True
            if logic_row.ins_upd_dlt == "ins" and hasattr(row, "CreatedOn") and row.CreatedOn is not None:
                created = row.CreatedOn
                if isinstance(created, str):
                    created = datetime.datetime.fromisoformat(created)
                if hasattr(row, "CreatedOnDay") and row.CreatedOnDay is None:
                    row.CreatedOnDay = created.strftime('%Y-%m-%d')
                    did_stamping = True
                if hasattr(row, "CreatedOnYearMonth") and row.CreatedOnYearMonth is None:
                    row.CreatedOnYearMonth = created.strftime('%Y-%m')
                    did_stamping = True
            if logic_row.ins_upd_dlt == "ins" and hasattr(row, "CreatedBy"):
                row.CreatedBy = Security.current_user().id \
                    if Config.SECURITY_ENABLED == True else 'public'
                did_stamping = True
            if logic_row.ins_upd_dlt == "upd" and hasattr(row, "UpdatedOn"):
                row.UpdatedOn = datetime.datetime.now()
                did_stamping = True
            if logic_row.ins_upd_dlt == "upd" and hasattr(row, "UpdatedBy"):
                row.UpdatedBy = Security.current_user().id  \
                    if Config.SECURITY_ENABLED == True else 'public'
                did_stamping = True
            if did_stamping:
                logic_row.log("early_row_event_all_classes - handle_all did stamping")

        # customs_desk legacy stamping (declaration_lifecycle R4, "Every save stamps the user and time"):
        # the legacy columns LAST_UPDT_USER_ID / LAST_UPDT_TMSTP, on insert and update, on any table that has them.
        row = logic_row.row
        if logic_row.ins_upd_dlt in ("ins", "upd") and hasattr(row, "LAST_UPDT_TMSTP"):
            row.LAST_UPDT_TMSTP = datetime.datetime.now()
            if hasattr(row, "LAST_UPDT_USER_ID"):
                row.LAST_UPDT_USER_ID = current_user_id(logic_row.session)
    Rule.early_row_event_all_classes(early_row_event_all_classes=handle_all)
