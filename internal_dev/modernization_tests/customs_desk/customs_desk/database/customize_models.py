from database import models
from safrs import jsonapi_attr
from sqlalchemy.orm import relationship, remote, foreign
import logging

app_logger = logging.getLogger(__name__)

from database.database_discovery.auto_discovery import discover_models
discover_models()

"""
If you wish to drive models from the database schema,
you can use this file to customize your schema (add relationships, derived attributes),
and preserve customizations over iterations (regenerations of models.py).

Called from models.py (classes describing schema, per introspection).

Your Code Goes Here
"""

# SysConfig.current() - convenience accessor for the single-row runtime-settings
# table (the starter.sqlite / System Creation Services pattern - see
# docs/training/logic_bank_api.md). SysConfig has no FK from any transactional table (it's
# a global settings row, not a per-row parent), so rule functions that need a threshold
# would otherwise each repeat `logic_row.session.query(models.SysConfig).first()` -
# duplicated code, and a common place to introduce a silent bug (a guessed fallback like
# `config.rate if config else 0.05` that never errors, just quietly uses the wrong value
# forever). Added conditionally: most projects do NOT have a SysConfig table at all, so this
# must not raise or log at import time when it's absent - only .current() itself raises,
# and only when actually called with no row present.
if hasattr(models, 'SysConfig'):
    def _sys_config_current(session=None):
        """Return the single SysConfig row (runtime thresholds/settings).

        Use `models.SysConfig.current()` instead of repeating
        `logic_row.session.query(models.SysConfig).first()` in every rule function.
        The session is optional: by default the request's session (safrs.DB.session), which is
        the one the rules run in, so a one-line formula lambda (which receives only row) can read
        a setting: `as_expression=lambda row: models.SysConfig.current().discount_percent`.
        Pass a session explicitly outside a request (a script with its own session).

        Raises RuntimeError if the row is missing - a missing SysConfig row means every
        threshold-based rule in the system would silently use None (or a guessed
        fallback), not a recoverable condition to paper over.
        """
        if session is None:
            import safrs
            session = safrs.DB.session
        config = session.query(models.SysConfig).first()
        if config is None:
            raise RuntimeError(
                "SysConfig has no row - rules that read SysConfig thresholds/settings "
                "depend on it. Seed one row before running any logic that calls "
                "SysConfig.current()."
            )
        return config

    models.SysConfig.current = staticmethod(_sys_config_current)


# ---------------------------------------------------------------------------------------------------------------------
# customs_desk / declaration_lifecycle (implement reqs)
# ---------------------------------------------------------------------------------------------------------------------

# Application-generated keys: every *_OID is 32 upper-case hex characters, made by the legacy Oid.next()
# (requirements.md "Keys"). A default on each 32-character string primary key, for every insert path (API, events, clone).
import uuid as _uuid
from sqlalchemy import ColumnDefault as _ColumnDefault, String as _String


def _legacy_oid() -> str:
    """A new 32-character key, in the format of the legacy Oid.next() (UUID, no dashes, upper case)."""
    return _uuid.uuid4().hex.upper()


for _cls in list(models.Base.registry._class_registry.values()):
    _table = getattr(_cls, "__table__", None)
    if _table is None:
        continue
    _pk = list(_table.primary_key.columns)
    if len(_pk) == 1 and isinstance(_pk[0].type, _String) and _pk[0].type.length == 32 and _pk[0].default is None:
        _pk[0].default = _ColumnDefault(_legacy_oid)
        _pk[0].default._set_parent(_pk[0])
        _cls._s_upsert = False   # SAFRS: a POST without the key would otherwise look the row up by the missing key


# R8 (Declaration Status): the action a button or message requests; Rule.state (logic) derives STATUS_CD from it.
from sqlalchemy.orm.attributes import flag_modified


def _action_attribute(on_class, action: str, state_column: str):
    """CUSTDECL action attribute: what a button sets, as a writable API attribute (PATCH {"status_action": "submit"})."""
    private = f"_{action}"

    def getter(self):
        return self.__dict__.get(private) if isinstance(self, on_class) else None

    def setter(self, value):
        self.__dict__[private] = value or None
        if value:
            flag_modified(self, state_column)          # an action alone is an UPDATE, so the rules run

    setattr(on_class, action, jsonapi_attr(getter).setter(setter))


_action_attribute(models.CUSTDECL, "status_action", "STATUS_CD")

import safrs as _safrs
from safrs import jsonapi_rpc as _jsonapi_rpc


def _decl_action(method_name: str, attribute: str):
    """CUSTDECL action method factory: the button, as an API operation (POST /api/CUSTDECL/<id>/<method_name>)."""
    @_jsonapi_rpc(http_methods=["POST"])
    def decl_action(self, *args, **kwargs):
        setattr(self, attribute, method_name)
        _safrs.DB.session.commit()
        return {"result": f"{method_name}: done", "status": self.STATUS_CD}
    decl_action.__name__ = method_name
    decl_action.__doc__ = f"CUSTDECL action {method_name}: sets CUSTDECL.{attribute}; Rule.state changes STATUS_CD."
    setattr(models.CUSTDECL, method_name, decl_action)


for _name in ("submit", "cancel"):          # the broker's buttons; ack/reject/hold/release come from the authority, timeout from the scan
    _decl_action(_name, "status_action")


if hasattr(models, 'SysConfig'):
    def _user_id() -> str:
        """Who: the signed-in user's name, else SysConfig.default_user_id (security off, seed scripts, messages, the timeout scan)."""
        from security.system.authorization import Security
        try:
            name = Security.current_user_name()
        except Exception:
            name = None
        if name in (None, "", "public"):
            name = models.SysConfig.current().default_user_id
        return (name or "SYSTEM")[:20]

    models.SysConfig.user_id = staticmethod(_user_id)
