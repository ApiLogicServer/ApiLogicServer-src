"""
Only an admin changes the controls: the settings (sys_config), the states and transitions of the process, and the
credit limit the rules check (docs/training/tasks_and_timers.md, section 1, guard 11). Not in the requirements:
logged in docs/requirements/ad-libs.md.
"""
from flask import has_request_context
from logic_bank.logic_bank import Rule
from database import models
from security.system.authorization import Security

ADMIN_ROLES = ['sa']        # security/declare_security.py: the admin user has role sa


def by_admin() -> bool:
    """ an admin is signed in, or there is no request (our own code: a seed script, a timer, a consumer) """
    return not has_request_context() or any(Security.current_user_has_role(r) for r in ADMIN_ROLES)


def declare_logic():
    """Guard 11: only an admin changes the controls of the Order to Cash process."""
    msg = "Only an admin changes the process controls (settings, states, transitions)"
    Rule.constraint(validate=models.SysConfig, as_condition=lambda row: by_admin(), error_msg=msg, name="controls_by_admin")
    Rule.constraint(validate=models.SysOrderState, as_condition=lambda row: by_admin(), error_msg=msg, name="controls_by_admin")
    Rule.constraint(validate=models.SysOrderTransition, as_condition=lambda row: by_admin(), error_msg=msg, name="controls_by_admin")
    Rule.constraint(validate=models.SysApprovalTaskState, as_condition=lambda row: by_admin(), error_msg=msg, name="controls_by_admin")
    Rule.constraint(validate=models.SysApprovalTaskTransition, as_condition=lambda row: by_admin(), error_msg=msg, name="controls_by_admin")
    Rule.constraint(validate=models.SysFulfillmentTaskState, as_condition=lambda row: by_admin(), error_msg=msg, name="controls_by_admin")
    Rule.constraint(validate=models.SysFulfillmentTaskTransition, as_condition=lambda row: by_admin(), error_msg=msg, name="controls_by_admin")
    Rule.constraint(validate=models.Customer, as_condition=lambda row, logic_row: by_admin() or not (logic_row.is_inserted() or logic_row.are_attributes_changed([models.Customer.credit_limit])), error_msg="Only an admin sets a Customer's credit limit", name="credit_limit_by_admin")
