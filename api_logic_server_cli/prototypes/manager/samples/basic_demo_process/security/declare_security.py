"""
Feature: Users

**Users** (password p): sam (sales, places Orders); joe and ann (sales managers);
pat (sales director); wes and kim (warehouse).
"""
from security.system.authorization import Grant, Security, Security, DefaultRolePermission, GlobalFilter
import logging
from database import models
import safrs

db = safrs.DB
session = db.session

app_logger = logging.getLogger(__name__)

declare_security_message = "No Grants Yet"  # printed in api_logic_server.py

"""
First, Activate Security: https://apilogicserver.github.io/Docs/Security-Activation/

Then, Declare Security here: https://apilogicserver.github.io/Docs/Security-Authorization/

See documentation: https://apilogicserver.github.io/Docs/Security-Overview/

Security is invoked on server start (api_logic_server_run), per activation in `config.py`

Your Code Goes Here - alter the starter code below to suit your needs
"""

class Roles():
    """ For code completion (auth data is the source of truth) 
    
    Revise these for your app's roles"""
    manager = "manager"
    teller = "teller"
    tenant = "tenant"
    customer = "customer"
    read_only = "readonly"
    admin = "CS_ADMIN"
    public="public"             # p1/p (no roles, but gets public)
    sales = "sales"                     # basic_demo_process: sam places Orders
    sales_manager = "sales_manager"     # joe, ann: approve Orders over the threshold
    sales_director = "sales_director"   # pat: approvals escalated
    warehouse = "warehouse"             # wes, kim: ship Orders
    sa="sa"
    default_roles_kcals = "default-roles-kcals"
    uma_authorization = "uma_authorization"
    
DefaultRolePermission(to_role=Roles.sa, can_read=True, can_update=True, can_insert=True, can_delete=True)
DefaultRolePermission(to_role=Roles.tenant, can_read=True, can_delete=True)
DefaultRolePermission(to_role=Roles.admin, can_read=True, can_insert=True,can_update=True, can_delete=True)
DefaultRolePermission(to_role=Roles.manager, can_read=True, can_insert=True,can_update=True, can_delete=False)
DefaultRolePermission(to_role=Roles.teller, can_read=True, can_insert=True,can_update=True, can_delete=False)
DefaultRolePermission(to_role=Roles.customer, can_read=True, can_insert=True,can_update=True, can_delete=False)
DefaultRolePermission(to_role=Roles.read_only, can_read=True, can_insert=False,can_update=False, can_delete=False)
DefaultRolePermission(to_role=Roles.public, can_read=True, can_insert=False,can_update=False, can_delete=False)
DefaultRolePermission(to_role=Roles.default_roles_kcals, can_read=True, can_insert=True,can_update=True, can_delete=False)
DefaultRolePermission(to_role=Roles.uma_authorization, can_read=True, can_insert=True,can_update=True, can_delete=False)

"""
**Process: Order to Cash**

**Users** (password p): sam (sales, places Orders); joe and ann (sales managers);
pat (sales director); wes and kim (warehouse).
"""
# The users and their roles are rows of database/authentication_db.sqlite (User, UserRole); roles named in SysConfig
# (approval_role, escalation_role, fulfillment_role) decide whose queue a task is in.
# basic_demo_process (Order to Cash): the people in the process read everything and act through updates; the rules
# decide who may do what (claim by team, act by holder) - see logic/logic_discovery/order_to_cash/
for _role in (Roles.sales, Roles.sales_manager, Roles.sales_director, Roles.warehouse):
    DefaultRolePermission(to_role=_role, can_read=True, can_insert=True, can_update=True, can_delete=False)
Grant(on_entity=models.Item, to_role=Roles.sales, can_read=True, can_insert=True, can_update=True, can_delete=True)  # sales removes Items while editing an Order
