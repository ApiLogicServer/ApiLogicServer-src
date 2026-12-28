""" flask event handlers for the admin app
        * return minified app
        * return admin.yaml file
"""

import logging, sys, io
from flask import Flask, redirect, send_from_directory, send_file, abort, jsonify
from werkzeug.utils import safe_join
from config.config import Config
from config.config import Args
from pathlib import Path
import os, inspect, re, mimetypes
from safrs import ValidationError
from api.system.api_utils import safe_log
from api.system.rule_notes import add_rule_notes

admin_logger = logging.getLogger(__name__)  # log levels: critical < error < warning(20) < info(30) < debug

# Windows: Python takes these from the registry, where .js can be text/plain.  Browsers then refuse gla's script (a module): blank page
for _type, _ext in (('text/javascript', '.js'), ('text/css', '.css'), ('image/svg+xml', '.svg')):
    mimetypes.add_type(_type, _ext)

did_send_spa = False
logged_admin_app = None

ADMIN_APPS = {'sra': 'safrs-react-admin-npm-build', 'gla': 'genai-logic-admin-build'}
""" the Admin Apps in the api_logic_server_cli package: name -> folder in create_from_model """

def get_admin_app() -> str:
    """
    return which Admin App to serve: a name in ADMIN_APPS, or the path of a build folder.  First one found:

    1. env variable APILOGICPROJECT_SRA (also from config/default.env)
    2. local to project: ui/safrs-react-admin
    3. ui/admin/admin.yaml - settings: style_guide: admin_app (from the Manager's system/style-guide.yaml, on create)
    4. sra
    """
    if from_env := os.environ.get("APILOGICPROJECT_SRA", '').strip():
        return from_env
    if Path('ui/safrs-react-admin/robots.txt').is_file():
        return 'ui/safrs-react-admin'
    try:  # a text scan: this runs for each file the app loads, and parsing a large admin.yaml is slow
        found = re.search(r"""^[ ]+admin_app:[ ]*(?:'([^']*)'|"([^"]*)"|([^#\n]*))""",
                          Path('ui/admin/admin.yaml').read_text(encoding='utf-8'), re.MULTILINE)
    except (OSError, UnicodeDecodeError):
        found = None
    return (next((each for each in found.groups() if each), '').strip() if found else '') or 'sra'

def get_sra_directory(args: Args) -> str:
    """
    return location of the minified Admin App (see get_admin_app), which can be...

    1. in the venv (from install or Docker) -- the normal case (small projects, less git)
    2. a build folder: local to project (ui/safrs-react-admin), or a path
    3. in env(APILOGICSERVER_HOME | APILOGICPROJECT_APILOGICSERVER_HOME)
        * eg, ...ApiLogicServer/venv/lib/python3.12/site-packages

    If the chosen one is not there, logs a warning and uses sra.
    
    This enables the sra code to be re-used, reducing app size 32MB -> 2.5 MB
    """
    admin_logger.debug("get_sra_directory - finding sra")
    global logged_admin_app
    admin_app = get_admin_app()
    directory = str(Path(admin_app).expanduser())
    if admin_app not in ADMIN_APPS and Path(directory).joinpath('robots.txt').is_file():
        admin_logger.debug("return_spa - using local directory")
    else:        # else use installed sra - from venv, or, for dev, in APILOGICSERVER_HOME
        try:     # works for installed, docker, codespaces.  not Azure
            from api_logic_server_cli.create_from_model import api_logic_server_utils as api_logic_server_utils
        except:  # should not occur normally (means: venv does not include cli)
            dev_home = os.getenv('APILOGICSERVER_HOME')
            if dev_home:
                admin_logger.debug("ApiLogicServer not in venv, trying APILOGICSERVER_HOME")
            else:
                dev_home = args.api_logic_server_home
                if dev_home:
                    admin_logger.debug("ApiLogicServer not in venv, trying APILOGICPROJECT_APILOGICSERVER_HOME")
                else:
                    dev_home = os.getenv('HOME')
                    if not dev_home:
                        raise Exception('ApiLogicServer not in venv, env APILOGICSERVER_HOME or HOME must be set')
            sys.path.append(dev_home)
            try:
                from api_logic_server_cli.create_from_model import api_logic_server_utils as api_logic_server_utils
            except:
                raise Exception('\n\nWrong venv (ApiLogicServer not in venv), or env APILOGICSERVER_HOME or HOME must be set\n.. VSCode users: Ctrl-Shift-P, Python: Select Interpreter > Use Python from "python.defaultInterpreterPath"\n\n')
        admin_logger.debug("return_spa - install directory")
        utils_str = inspect.getfile(api_logic_server_utils)
        installed = Path(utils_str).parent
        sra_path = installed.joinpath(ADMIN_APPS.get(admin_app, ADMIN_APPS['sra']))
        if admin_app not in ADMIN_APPS or not sra_path.joinpath('robots.txt').is_file():
            if logged_admin_app != admin_app:
                admin_logger.warning(f'Admin App "{admin_app}" not found - using sra')
            sra_path = installed.joinpath(ADMIN_APPS['sra'])
        directory = str(sra_path)
    if logged_admin_app != admin_app:
        logged_admin_app = admin_app
        admin_logger.info(f'Admin App: {directory}')
    return directory


def get_project_apps(flask_app: Flask, args: Args) -> list[str]:
    """
    return this project's admin apps: each ui/admin/<name>.yaml is an app, at /admin/<name>.  admin.yaml is first.

    Omits files that are not apps this server can run:
        * not an admin app (no resources), or cannot be read
        * none of its tables are in the api, eg authentication_admin.yaml in a project without add-auth
        * admin-merge.yaml (from rebuild)
    """
    served = {str(each_rule) for each_rule in flask_app.url_map.iter_rules()}
    apps = []
    for each_file in sorted(Path('ui/admin').glob('*.yaml'), key=lambda file: (file.stem != 'admin', file.stem.lower())):
        try:
            content = each_file.read_text(encoding='utf-8')
        except (OSError, UnicodeDecodeError):
            continue
        # a text scan: parsing a large yaml is slow
        resources = re.search(r'^resources:[^\n]*\n((?:[ ]+[^\n]*\n|[ ]*#[^\n]*\n|[ ]*\n)*)', content + '\n', re.MULTILINE)
        names = re.findall(r"""^  ['"]?([^\s'":#]+)['"]?:""", resources.group(1), re.MULTILINE) if resources else []
        if each_file.stem != 'admin-merge' and any(f'{args.api_prefix}/{each}/' in served or f'{args.api_prefix}/{each}' in served for each in names):
            apps.append(each_file.stem)
    return apps


def admin_events(flask_app: Flask, args: Args, validation_error: ValidationError):
    """ events for serving minified safrs-admin, using admin.yaml
    """

    @flask_app.route("/admin/<path:path>")
    def start_custom_app_return_spa(path=None):
        """ Step 1 - Start Custom App, and return minified safrs-react-admin app (acquired from safrs-react-admin/build) 
            Custom url: http://localhost:5656/admin/custom_app
        """
        global did_send_spa
        admin_logger.debug(f'API Logic Server - Start Custom App, return minified sra')
        if True or not did_send_spa:  # debug info
            did_send_spa = True
            admin_logger.info(f'\nStart Custom App ({safe_log(path)}): return spa "ui/safrs-react-admin", "index.html"\n')
        directory = get_sra_directory(args)  # e.g, ...venv/lib/python3.11/site-packages/api_logic_server_cli/create_from_model/safrs-react-admin-npm-build
        return send_from_directory(directory, 'index.html')  # unsure how admin finds custom url

    @flask_app.route('/admin')
    @flask_app.route('/admin/')
    @flask_app.route('/admin/index.html')
    @flask_app.route('/')
    def start_default_app():
        """ Step 1 - Start default Admin App 
            Default URL: http://localhost:5656/ 

            gla: /admin/admin, since each ui/admin/<name>.yaml is an app at /admin/<name>.  /admin-app/index.html also works.
        """
        start = '/admin-app/index.html' if get_admin_app() in ('sra', 'ui/safrs-react-admin') else '/admin/admin'
        admin_logger.info(f'API Logic Server - Start Default App - redirect {start}')
        return redirect(start)

    @flask_app.route('/admin_apps')
    def admin_apps():
        """ this project's admin apps, for the user menu: ["admin", "Todo_admin"] """
        return jsonify(get_project_apps(flask_app, args))

    @flask_app.route("/admin-app/<path:path>")
    def return_spa(path=None):
        """ Step 2 - return minified sra for default admin app
        """
        global did_send_spa
        if path == "home.js":
            directory = "ui/admin"
        else:
            directory = get_sra_directory(args)

        if not did_send_spa:
            did_send_spa = True
            admin_logger.debug(f'return_spa - directory = {directory}, path= {safe_log(path)}')

        return send_from_directory(directory, path)


    @flask_app.route('/ui/admin/<path:path>')
    def admin_yaml(path=None):
        """ Step 3 - return admin file response (to now-running safrs-react-admin app)
            and text-substitutes to get url args from startup args (avoid specify twice for *both* server & admin.yaml)

            api_root: {http_type}://{swagger_host}:{port}/{api} (from ui_admin_creator)

            authentication:
                endpoint: {http_type}://{swagger_host}:{port}/api/auth/login     or...
                    e.g. http://localhost:5656/ui/admin/admin.yaml

            authentication:
                keycloak:
                    url: args.keycloak_url
                    realm: args.realm
                    clientId: args.alsclient

        """
        use_type = "mem"
        if use_type == "mem":
            safe_path = safe_join('ui/admin', path)
            if safe_path is None:
                abort(404)
            if 'suggestions' in [each.lower() for each in Path(os.path.normpath(path)).parts]:
                abort(404)  # not for everyone: api/api_discovery/page_help.py serves them, to signed-in users
            if not os.path.isfile(safe_path):
                abort(404)  # eg, /admin/no_such_app
            with open(safe_path, "r", encoding='utf-8') as f:  # path is admin.yaml for default url/app
                content = f.read()

            if args.client_uri is not None:
                content = content.replace(
                    '{http_type}://{swagger_host}:{port}',
                    args.client_uri
                )
                content = content.replace("{api}", args.api_prefix[1:])
            else:
                content = content.replace("{http_type}", args.http_scheme)
                content = content.replace("{swagger_host}", args.swagger_host)
                content = content.replace("{port}", str(args.swagger_port))  # note - codespaces requires 443 here (typically via args)
                content = content.replace("{api}", args.api_prefix[1:])

            if Config.SECURITY_ENABLED == False:
                content = content.replace("authentication", 'no-authentication')
                content = content.replace("'{system-default}'", 'no-authentication')
            else:
                provider_name = str(Config.SECURITY_PROVIDER)
                if "keycloak" in provider_name:
                    s = (f'\n'
                        f'  keycloak:\n'
                        f'    url: {args.keycloak_base}\n'
                        f'    realm: {args.keycloak_realm}\n'
                        f'    clientId: {args.keycloak_client_id}\n'
                    )   
                    content = content.replace("'{system-default}'", s)
                elif "sql" in provider_name:
                    sql_auth_config = f'\n  endpoint: {args.http_scheme}://{args.swagger_host}:{args.swagger_port}/{args.api_prefix[1:]}/auth/login\n'
                    content = content.replace("'{system-default}'", sql_auth_config)
                elif getattr(Config.SECURITY_PROVIDER, 'auth_config', None):
                    content = content.replace("'{system-default}'", Config.SECURITY_PROVIDER.auth_config)
                else:
                    sys.exit(f"ERROR[admin_loader]: unknown security type: {Config.SECURITY_PROVIDER}")         

            if path.endswith('.yaml'):
                # what the rules say: a tip on each derived column, and which fields are for one type only
                content = add_rule_notes(content, for_sra=get_admin_app() in ('sra', 'ui/safrs-react-admin'))

            admin_logger.debug(f'loading ui/admin/admin.yaml')
            mem = io.BytesIO(str.encode(content))
            if debug_repoonse := False:  # debug, to verify url/security content
                mem = io.BytesIO(str.encode(content))
                mem_array = mem.getvalue().decode('utf-8').split('\n')
                logging.info(f'admin_yaml() - response: \n{mem_array}')    
            return send_file(mem, mimetype='text/yaml')
        else:
            response = send_file("ui/admin/admin.yaml", mimetype='text/yaml')
            return response

    @flask_app.route('/ui/images/<path:path>')
    def get_image(path=None):
        """ return requested image
            data: Employee/janet.jpg
            url:  http://localhost:5656/ui/images/Employee/janet.jpg
        """
        response = send_from_directory("ui/images", path, mimetype='image/jpeg')
        return response


    @flask_app.errorhandler(ValidationError)
    def handle_exception(e: ValidationError):
        res = {'code': e.status_code,
            'errorType': 'Validation Error',
            'errorMessage': e.message}
        #    if debug:
        #        res['errorMessage'] = e.message if hasattr(e, 'message') else f'{e}'

        return res, 400


    @flask_app.after_request
    def after_request(response):
        '''
        Enable CORS. Disable it if you don't need CORS or install Cors Library
        https://parzibyte.me/blog
        '''
        response.headers[
            "Access-Control-Allow-Origin"] = "*"  # <- You can change "*" for a domain for example "http://localhost"
        response.headers["Access-Control-Allow-Credentials"] = "true"
        response.headers["Access-Control-Allow-Methods"] = "POST, GET, OPTIONS, PUT, DELETE, PATCH"
        response.headers["Access-Control-Allow-Headers"] = \
            "Accept, Content-Type, Content-Length, Accept-Encoding, X-CSRF-Token,  X-Requested-With, X-Auth-Token, Authorization, Access-Control-Allow-Origin"
                #"access-control-allow-origin, authorization, content-type
        response.headers["Access-Control-Expose-Headers"] = "X-Auth-Token, Content-disposition, X-Requested-With"
        #response.headers["Content-Type"] = "application/json, text/html"
        
        admin_logger.debug(f'cors after_request - response: {str(response)}')
        return response
