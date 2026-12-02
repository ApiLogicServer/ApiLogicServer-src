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

"""
Feature: Security

**R13. Authentication.** Every request needs a Keycloak bearer token (realm `kcals`, RS256, signature, issuer and expiry verified; audience not checked), else HTTP 401 (`missing bearer token` / `invalid token: ...`). Open without a token: `/health`, `/kafka_log`, `/consume_debug/*`.

**R14. Sales users see only some customers.** A user with the `sales` role sees, updates and deletes only customers whose `credit_limit` ≥ 3000 or whose `balance` > 0. The role comes from the token's realm roles, or from the user name being in the `SALES_USERS` setting (default `u1`), because the realm has no user with that role. Other users see all rows.

**Decision for the build (2026-12-01):** `/consume_debug/*` stays open in development, and is turned off in production (`APILOGICPROJECT_CONSUME_DEBUG = false`).
"""

class Roles():
    """ For code completion (auth data is the source of truth: devops/keycloak/import/kcals-*.json) """
    sales = "sales"
    sa = "sa"
    manager = "manager"
    tenant = "tenant"
    customer = "customer"
    renter = "renter"
    dev = "dev"
    default_roles_kcals = "default-roles-kcals"
    public = "public"             # a user with no roles

# R13: the legacy authorizes every authenticated user for every table; only the sales row filter (R14) restricts.
for _each_role in [Roles.sales, Roles.manager, Roles.tenant, Roles.customer, Roles.renter, Roles.dev,
                   Roles.default_roles_kcals, Roles.public]:
    DefaultRolePermission(to_role=_each_role, can_read=True, can_insert=True, can_update=True, can_delete=True)

# R14: grants are OR'd - a sales user sees (and so updates and deletes) customers matching either filter
Grant(  on_entity    = models.Customer,
        to_role      = Roles.sales,
        filter       = lambda: models.Customer.credit_limit >= 3000,
        filter_debug = "R14: credit_limit >= 3000")

Grant(  on_entity    = models.Customer,
        to_role      = Roles.sales,
        filter       = lambda: models.Customer.balance > 0,
        filter_debug = "R14: balance > 0")
