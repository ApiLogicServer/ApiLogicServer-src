import functools
import inspect
import flask
import safrs
import importlib
import pathlib
import logging as logging
import flask_sqlalchemy

# use absolute path import for easier multi-{app,model,db} support
force_import = __import__("database.database_discovery.authentication_models")
database = __import__('database')
app_logger = logging.getLogger(__name__)
app_logger.debug("api/expose_api_models.py - endpoint for each table")

def add_check_sum(cls):
    """
    Checksum decorator for each model
    """
    @safrs.jsonapi_attr
    def _check_sum_(self):
        if isinstance(self, flask_sqlalchemy.model.DefaultMeta) or not hasattr(self, "_check_sum_property"):   # property does not exist during initialization
            return None
        return self._check_sum_property

    @_check_sum_.setter
    def _check_sum_(self, value):
        self._check_sum_property = value

    cls.S_CheckSum = _check_sum_
    return cls

ADMIN_ONLY = True
""" True: only administrators (role sa) can use these tables.  Set by add-auth, for the user tables. """

WRITE_ONLY = ['password_hash']
""" attributes that can be set, but are never returned """


def access_required(fn):
    """
    When security is enabled, these tables require sign-in, like the main database.
    If ADMIN_ONLY, they also require the sa role.  (Security disabled: no checks, like the main database.)
    """
    @functools.wraps(fn)
    def check_access(*args, **kwargs):
        from config.config import Args
        if Args.instance.security_enabled and flask.request.endpoint != 'api.authentication-User.login':
            from flask_jwt_extended import verify_jwt_in_request
            verify_jwt_in_request()     # not signed in: 401
            if ADMIN_ONLY:
                from security.system.authorization import Security
                if not (Security.current_user_has_role('sa') or getattr(Security.current_user(), 'id', None) == 'sa'):
                    message = 'Only an administrator (role sa) can use the user tables'
                    return flask.make_response(flask.jsonify(errors=[
                        {'title': message, 'detail': message, 'code': '403'}]), 403)
        return fn(*args, **kwargs)
    return check_access


def hide_write_only(cls):
    """ Omit WRITE_ONLY attributes from every response """
    to_dict = cls.to_dict

    def to_dict_visible(self, *args, **kwargs):
        return {name: value for name, value in to_dict(self, *args, **kwargs).items() if name not in WRITE_ONLY}

    cls.to_dict = to_dict_visible
    return cls


def add_service(app, api, project_dir, swagger_host: str, PORT: str, method_decorators ):
    """ Called by api_discovery to 
    * expose API for each model (using introspection)

    Args:
        app (_type_): _description_
        api (_type_): _description_
        project_dir (_type_): _description_
        swagger_host (str): _description_
        PORT (str): _description_
        method_decorators (_type_): not used here, see access_required

    Returns:
        _type_: _description_
    """    

    # Get all the subclasses of the Base class and expose them in the api
    for name, obj in inspect.getmembers(database.database_discovery.authentication_models):
        if inspect.isclass(obj) and issubclass(obj, database.models.SAFRSBaseX) and obj is not database.models.SAFRSBaseX:
            app_logger.info(f"Exposing /{name}")
            api.expose_object(hide_write_only(add_check_sum(obj)), method_decorators= [access_required])

    return api
