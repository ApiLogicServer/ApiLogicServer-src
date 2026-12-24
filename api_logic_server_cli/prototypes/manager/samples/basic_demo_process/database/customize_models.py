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
# Order to Cash: actions (the buttons) for Rule.state - see logic/logic_discovery/order_to_cash/
#   Each state column has a transient action attribute (order_action, task_action), exposed as a writable API attribute
#   (PATCH), and one POST method per action: POST /api/Order/<id>/submit, POST /api/SysTaskOrderApproval/<id>/claim, ...
# ---------------------------------------------------------------------------------------------------------------------
import safrs as _safrs
from safrs import jsonapi_rpc as _jsonapi_rpc
from sqlalchemy.orm.attributes import flag_modified as _flag_modified


def _action_attribute(on_class, action: str, state_column: str):
    """Action attribute: what a button sets, as a writable API attribute (PATCH); Rule.state reads it."""
    private = f"_{action}"

    def getter(self):
        return self.__dict__.get(private) if isinstance(self, on_class) else None

    def setter(self, value):
        self.__dict__[private] = value or None
        if value:
            _flag_modified(self, state_column)          # an action alone is an UPDATE, so the rules run

    setattr(on_class, action, jsonapi_attr(getter).setter(setter))


def _action_method(on_class, method_name: str, attribute: str):
    """Action method factory: the button, as an API operation (POST /api/<Class>/<id>/<method_name>)."""
    @_jsonapi_rpc(http_methods=["POST"])
    def action(self, *args, **kwargs):
        setattr(self, attribute, method_name)
        _safrs.DB.session.commit()
        return {"result": f"{method_name}: done"}
    action.__name__ = method_name
    action.__doc__ = f"{on_class.__name__} action {method_name}: sets {on_class.__name__}.{attribute}; Rule.state changes the state."
    setattr(on_class, method_name, action)


if hasattr(models, 'SysTaskOrderApproval'):
    _action_attribute(models.Order, "order_action", "order_status")
    for _name in ("submit", "cancel"):                       # approve, reject and ship come from the tasks, not the Order
        _action_method(models.Order, _name, "order_action")

    _action_attribute(models.SysTaskOrderApproval, "task_action", "task_status")
    for _name in ("claim", "release", "approve", "reject"):
        _action_method(models.SysTaskOrderApproval, _name, "task_action")

    _action_attribute(models.SysTaskOrderFulfillment, "task_action", "task_status")
    for _name in ("claim", "release", "ship"):
        _action_method(models.SysTaskOrderFulfillment, _name, "task_action")
