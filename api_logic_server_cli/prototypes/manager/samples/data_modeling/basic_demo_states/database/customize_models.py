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

# SysConfig.current(session) - convenience accessor for the single-row runtime-settings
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
    def _sys_config_current(session):
        """Return the single SysConfig row (runtime thresholds/settings).

        Use `models.SysConfig.current(logic_row.session)` instead of repeating
        `logic_row.session.query(models.SysConfig).first()` in every rule function.

        Raises RuntimeError if the row is missing - a missing SysConfig row means every
        threshold-based rule in the system would silently use None (or a guessed
        fallback), not a recoverable condition to paper over.
        """
        config = session.query(models.SysConfig).first()
        if config is None:
            raise RuntimeError(
                "SysConfig has no row - rules that read SysConfig thresholds/settings "
                "depend on it. Seed one row before running any logic that calls "
                "SysConfig.current()."
            )
        return config

    models.SysConfig.current = staticmethod(_sys_config_current)


# Order action attributes, exposed to the API: PATCH /api/Order/<id> with {"fulfillment_action": "submit"}.
# Rule.state installs a plain (unexposed) action attribute unless the class already has one; SAFRS publishes only
# @jsonapi_attr attributes, so without this a PATCH of the action is silently ignored (200, nothing changes).
# Defined here, before the logic loads, so Rule.state uses it. Same contract as Rule.state's own: the value is kept
# in self.__dict__["_<action>"] (LogicBank clears it after the flush) and setting it marks the state column changed.
from sqlalchemy.orm.attributes import flag_modified


def _action_attribute(on_class, action: str, state_column: str):
    """Order action attribute: what a button sets, as a writable API attribute (PATCH, with or without other edits)."""
    private = f"_{action}"

    def getter(self):
        return self.__dict__.get(private) if isinstance(self, on_class) else None

    def setter(self, value):
        self.__dict__[private] = value or None
        if value:
            flag_modified(self, state_column)          # an action alone is an UPDATE, so the rules run

    setattr(on_class, action, jsonapi_attr(getter).setter(setter))


_action_attribute(models.Order, "fulfillment_action", "fulfillment_status")
_action_attribute(models.Order, "payment_action", "payment_status")


# Order actions (the buttons on the Order form): POST /api/Order/<id>/<action>.
# Each sets the transient action attribute that Rule.state installs (fulfillment_action / payment_action) and commits;
# Rule.state moves the state from the transition rows, and the rules gated on the state or action run.
# Feature: Order Fulfillment  /  Feature: Order Payment
import safrs
from safrs import jsonapi_rpc


def _order_action(method_name: str, attribute: str):
    """Order action method factory: the button, as an API operation (POST /api/Order/<id>/<method_name>)."""
    @jsonapi_rpc(http_methods=["POST"])
    def order_action(self, *args, **kwargs):
        setattr(self, attribute, method_name)
        safrs.DB.session.commit()
        return {"result": f"{method_name}: done", "fulfillment_status": self.fulfillment_status,
                "payment_status": self.payment_status}
    order_action.__name__ = method_name
    order_action.__doc__ = f"Order action {method_name}: sets Order.{attribute}; Rule.state moves the state."
    setattr(models.Order, method_name, order_action)


for _name in ("submit", "approve_discount", "reject_discount", "ship", "cancel"):
    _order_action(_name, "fulfillment_action")
for _name in ("invoice", "pay"):
    _order_action(_name, "payment_action")
