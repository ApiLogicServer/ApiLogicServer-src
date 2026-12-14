# -*- coding: utf-8 -*-

import re
import shutil
import subprocess, os, sys
from pathlib import Path
from os.path import abspath
from api_logic_server_cli.cli_args_project import Project
import logging
from shutil import copyfile
import contextlib
log = logging.getLogger(__name__)



def resolve_home(name: str) -> str:
    """
    :param name: a file name, eg, ~/Desktop/a.b
    :return: /users/you/Desktop/a.b

    This just removes the ~, the path may still be relative to run location
    """
    result = name
    if result.startswith("~"):
        result = str(Path.home()) + result[1:]
    return result


def get_project_directory_and_api_name(project):
    """
    user-supplied project_name, less the tilde (which might be in project_name); typically relative to cwd.

    check that docker has a volume for the project directory

    :param project_name: a file name, eg, ~/Desktop/a.b
    :param api_name: defaults to 'api'
    :param multi_api: cli arg - e.g., set by alsdock

    :return:
            rtn_project_directory -- /users/you/Desktop/a.b (removes the ~); handles 'curr' (. ./)

            rtn_api_name -- api_name, or last node of project_name if multi_api or api_name is "."

            rtn_merge_into_prototype -- preserve contents of current (".", "./") *prototype* project
    """

    rtn_project_directory = project.project_name    # eg, '../../servers/ApiLogicProject'
    rtn_api_name = project.api_name                 # typically api
    rtn_merge_into_prototype = False

    if project.is_docker:
        if rtn_project_directory == '.' or rtn_project_directory == './':
            log.info(f'  .. docker operation enabled on current project: {rtn_project_directory}')
        elif rtn_project_directory.startswith("/"):
            log.info(f'  .. docker operation enabled on volume/path: {rtn_project_directory}')
        else:
            log.info(f'  ..cwd: {str(os.getcwd())}\n')
            rtn_project_directory = str(os.getcwd()) + '/' + rtn_project_directory
            if rtn_project_directory.startswith("/home/api_logic_server"):  # this is @als - not for projects!
                log.error(f'\n\nError: Docker requires absolute path for project directory: {rtn_project_directory}\n')
                exit(1)
            log.info(f'  ..docker using default directory: {rtn_project_directory}\n')
           
    if rtn_project_directory.startswith("~"):
        rtn_project_directory = str(Path.home()) + rtn_project_directory[1:]
    if rtn_project_directory == '.' or rtn_project_directory == './':
        rtn_project_directory = project.os_cwd
        rtn_merge_into_prototype = True
        msg = ''
        if rtn_project_directory == get_api_logic_server_dir():
            rtn_project_directory = str( Path(get_api_logic_server_dir()).joinpath('ApiLogicProject'))
            msg = ' <dev>'
        log.debug(f'1. Update current project: {rtn_project_directory}{msg}')
    project_path = Path(rtn_project_directory)
    project_path_last_node = project_path.parts[-1]
    if project.multi_api or project.api_name == ".":
        rtn_api_name = project_path_last_node
    return rtn_project_directory, \
        rtn_api_name, \
        rtn_merge_into_prototype

def copy_md(project, from_doc_file: str, to_project_file: str = "README.md"):
    """ Copy readme files (and remove !!!) from:
    
    1. github (to acquire more recent version since release)
    
    2. dev docs, iff exists (**gold version in docs, not prototypes**).

    Used by Sample-AI; Sample-Integration (nw-), Tutorial, Tutorial-3 (3 projects), Sample-Basic-Demo; Manager

    Removing !!! -- special handling

    1. An admonition (`!!! type "title"` + 4-space-indented body) becomes a <blockquote>:
       the title in bold, the body unindented. The block ends at the first non-blank line
       that is not indented (as in mkdocs). Renders in plain VS Code preview, Markdown
       Preview Enhanced and GitHub, mermaid included. (Before Dec 2026 the body kept its
       indent, so every viewer showed it as a code block.)

    2. The mkdocs-only <style>...</style> block is dropped (GitHub shows it as text).

    Image references are made absolute (to github).

    Doc Links are made absolute.

    See: https://apilogicserver.github.io/Docs/Architecture-Internals/#docs-used-in-project-creation

    Args:
        project (ProjectRun or Path): project object (project name, etc)
        from_doc_file (str): eg, Sample-Basic_Demo.md (no docs/)
        to_project_file (str, optional): location of target. Defaults to "README.md".
    """

    exceptions = ['webgenai/README.md', 'samples/requirements']  # mgr readmes to itself - do not fix

    if isinstance(project, Path):
        project_path = project
    else:
        project_path = project.project_directory_path

    to_file = project_path.joinpath(to_project_file)
    docs_path = Path(get_api_logic_server_dir()).parent.parent
    from_doc_file_path = docs_path.joinpath(f'Docs/docs/{from_doc_file}')

    import requests
    import time
    # cache-bust: raw.githubusercontent.com CDN-edge-caches responses (~5 min) with
    # no regard for query strings, so a fetch shortly after a push can silently
    # return stale content with no error. The timestamp param forces a cache miss.
    file_src = f"https://raw.githubusercontent.com/ApiLogicServer/Docs/main/docs/{from_doc_file}?t={int(time.time())}"
    try:
        r = requests.get(file_src, headers={"Cache-Control": "no-cache"})
        if r.status_code == 200:
            readme_data = r.content.decode('utf-8')
            try:
                with open(str(to_file), "w", encoding="utf-8") as readme_file:  # encoding allows for chars like 💡
                    readme_file.write(readme_data)
                # log message if write fails
                if not to_file.exists():
                    log.error(f"Failed to write README file to {to_file}")
            except Exception as e:
                log.error(f"Exception occurred while writing to {to_file}: {e}")
    except requests.exceptions.ConnectionError as conerr: 
        # without this, windows fails if network is down
        pass    # just fall back to using the pip-installed version
    except Exception as e:     # do NOT fail 
        log.error(f'Manager Readme Creation from Git (docs) Failed (often due to illegal characters): {e}')
        pass    # just fall back to using the pip-installed version

    use_git = True  # FIXME temp debug
    if use_git and os.path.isfile(from_doc_file_path):  # if in dev, use the latest latest
        copyfile(src = from_doc_file_path, dst = to_file)
    
    # now remove the !!, and unindent (mkdocs features fail in a readme)
    if not to_file.exists():    # can occur if offline
        shutil.copy(Path(get_api_logic_server_dir()).joinpath('prototypes/base').joinpath('readme.md'), 
                    to_file)
    else:
        with open(str(to_file), "r", encoding='utf-8') as readme_file:
            readme_lines_mkdocs = readme_file.readlines()    
        readme_lines_md = []
        in_mkdocs_block = False
        in_style_block = False
        do_process_code_block_titles = False
        db_line_num = 0
        for each_line in readme_lines_mkdocs:
            db_line_num += 1
            if "title: Instant Microservices" in each_line:
                debug_str = "Good Breakpoint"
            if "from docsite" in each_line:
                each_line = each_line.replace("from docsite", "from docsite, for readme")
            if not in_mkdocs_block and (in_style_block or each_line.strip().startswith('<style>')):
                in_style_block = '</style>' not in each_line   # mkdocs-only CSS: drop it
                continue
            if in_mkdocs_block and each_line.strip() and not each_line.startswith('    '):
                readme_lines_md.append("\n</blockquote>\n\n")   # admonition ends at first unindented line
                in_mkdocs_block = False
            if each_line.startswith('!!'):
                in_mkdocs_block = True
                title_match = re.match(r'^!!!?\s*\S+(?:\s+"(.*)")?', each_line.strip())
                block_header = (title_match.group(1) or '') if title_match else ''
                block_header = block_header.replace(':bulb:', '').strip()
                readme_lines_md.append("\n<blockquote>\n\n")
                if block_header:
                    readme_lines_md.append(f"**{block_header}**\n\n")
            else:
                if in_mkdocs_block and each_line.startswith('    '):
                    each_line = each_line[4:]
                each_line = each_line.replace('{:target="_blank" rel="noopener"}', '')
                # Images are served from raw.githubusercontent.com: the github.com/.../blob/...?raw=true
                # form intermittently returns 503 to direct fetches, which breaks images in Codespaces
                # and the VS Code preview (Oct 2026). raw.githubusercontent.com needs no ?raw=true.
                is_abs_image = "https://github.com/ApiLogicServer" in each_line or "https://raw.githubusercontent.com/ApiLogicServer" in each_line
                if each_line.startswith('![') or each_line.startswith('[![') or each_line.startswith('    !['):
                    if not is_abs_image:     # make doc-relative urls absolute...
                        if "creates-and-runs-video" in each_line:
                            debug_stop = "good stop"
                        each_line = each_line.replace('images', 'https://raw.githubusercontent.com/ApiLogicServer/Docs/main/docs/images')
                    else:
                        pass # image is absolute - don't alter
                # same absolute-ification for HTML <img src="images/...">  tags — the check above
                # only catches markdown ![]() syntax; a hand-written <img> tag (used for images
                # that need width=/align= attributes markdown can't express) was silently left as
                # a relative doc-site path, which 404s once copied into a Manager that has no
                # images/ folder of its own. Confirmed real failure (Manager-readme.md, Sep 2026):
                # 4 <img> tags added for EAI/MCP/AI-Rules/Vibe-gallery proof images rendered as
                # broken images on every machine except one with org_git/Docs checked out alongside.
                # Source uses '../images/' (mkdocs serves the page at /Manager-readme/, so a raw <img>
                # needs the ../ - unlike markdown ![](), which mkdocs rewrites itself); 'images/' still accepted.
                if ('<img src="images/' in each_line or '<img src="../images/' in each_line) and not is_abs_image:
                    each_line = each_line.replace('<img src="../images/', '<img src="images/')
                    each_line = each_line.replace('<img src="images/', '<img src="https://raw.githubusercontent.com/ApiLogicServer/Docs/main/docs/images/')
                # also normalize image URLs already written absolute in the source doc (hand-written
                # <img> tags with github.com/.../blob/...?raw=true), so every image uses the same host
                if 'github.com/ApiLogicServer/Docs/blob/main/docs/images/' in each_line:
                    each_line = re.sub(r'https://github\.com/ApiLogicServer/Docs/blob/main/docs/images/([^"\'()\s?]+)(?:\?raw=true)?',
                                       r'https://raw.githubusercontent.com/ApiLogicServer/Docs/main/docs/images/\1', each_line)
                if '.md' in each_line:
                    is_exception = False
                    for each_exception in exceptions:
                        if each_exception in each_line:
                            is_exception = True
                    if is_exception:
                        pass
                    else:
                        # replace (<name>.md) with (https://apilogicserver.github.io/Docs/<name>), and
                        # (for non-copilot lines) drop the now-redundant '.md' from the visible [label] -
                        # but leave samples/...md links completely alone: those are local-relative paths
                        # into the Manager's own pre-built samples/ tree, not Docs site pages. Without
                        # this guard, every README link to a pre-built sample readme (e.g.
                        # samples/basic_demo_eai/readme.md) gets silently rewritten to a nonexistent
                        # Docs URL on every Manager creation/refresh.
                        #
                        # The target character class excludes ) [ ] on purpose: a real link target
                        # (path or URL) never contains those, but a line with two adjacent links —
                        # e.g. "[text](samples/x.md) ([↗](https://github.com/.../x.md))" — otherwise
                        # lets [^)]+ cross the inner "[↗](" and swallow the second link's opening
                        # paren/bracket into the first match, corrupting both links into one garbled
                        # URL. Confirmed real failure (Manager-readme.md, Sep 2026): every sample
                        # whose .md link was immediately followed by a "([↗](...))" companion link
                        # came out as "(https://apilogicserver.github.io/Docs/[↗](https://...))".
                        keep_md_label = 'copilot' in each_line or 'Copilot' in each_line
                        def _md_link_sub(m):
                            target = m.group(1)
                            if target.startswith('samples/') or target.startswith('docs/') \
                                    or target.startswith('http://') or target.startswith('https://'):
                                return m.group(0)  # leave samples/...md, project-relative docs/...md (eg docs/requirements/ad-libs.md), and absolute URLs untouched
                            new_target = f'https://apilogicserver.github.io/Docs/{target}'
                            return f'({new_target})'
                        each_line = re.sub(r'\(([^()\[\]]+\.md)\)', _md_link_sub, each_line)
                        if not keep_md_label:
                            # strip '.md' from labels/text outside of protected spans (hmm...
                            # todo: find out why this exists) - segment on samples/...md AND
                            # github.com/...md spans so the blanket strip can't reach inside a
                            # real file path/URL that needs its extension to resolve. Only
                            # github.com (not the synthesized apilogicserver.github.io/Docs
                            # links, which are Docs-site pages without a .md extension) is
                            # protected here — confirmed real failure alongside the above: the
                            # companion "[↗](https://github.com/.../x.md)" link had its .md
                            # silently stripped by this same blanket replace, turning a working
                            # GitHub file link into a 404.
                            #
                            # Also protect `backticked` spans: a literal filename in code
                            # formatting (e.g. `requirements.md`) names a real file the reader
                            # must type or open; stripping its extension turns the instruction
                            # into one that names a file that doesn't exist. Confirmed real
                            # failure (Manager-readme.md, Oct 2026): "edit its `requirements.md`"
                            # came out as "edit its `requirements`" on every Manager refresh.
                            parts = re.split(r'(`[^`]*\.md[^`]*`|samples/[^\s)]*\.md|(?<=\()docs/[^\s)]*\.md|https?://github\.com/[^\s)]*\.md)', each_line)
                            for i in range(0, len(parts), 2):  # even indices = outside protected spans
                                parts[i] = parts[i].replace('.md', '')
                            each_line = ''.join(parts)
                        pass
                if 'process_code_block_titles' in each_line:  # update front matter to get this
                    do_process_code_block_titles = True
                if do_process_code_block_titles and 'title=' in each_line:
                    # extract the quoted text after 'title=' into title
                    match = re.search(r'title\s*=\s*["\']([^"\']+)["\']', each_line)
                    if match:
                        title = match.group(1)
                        label_line = '**' + title + ':**\n'
                        # skip if the author already hand-wrote this exact label just above the fence
                        prior_non_blank = next((line for line in reversed(readme_lines_md) if line.strip()), '')
                        if prior_non_blank.strip() != label_line.strip():
                            readme_lines_md.append(label_line)
                readme_lines_md.append(each_line)
        if in_mkdocs_block:
            readme_lines_md.append("\n</blockquote>\n")
        with open(str(to_file), "w", encoding='utf-8') as readme_file:
            readme_file.writelines(readme_lines_md)
    pass



def get_abs_db_url(msg, project: Project, is_auth: bool = False):
    """
    non-relative db location - we work with this

    handle db_url abbreviations (nw, nw-, todo, allocation, etc)

         * https://apilogicserver.github.io/Docs/Data-Model-Examples/

    but NB: we copy sqlite db to <project>/database - see create_project_with_nw_samples (below)

    also: compute physical nw db name (usually nw-gold) to be used for copy

    returns abs_db_url, nw_db_status - the real url (e.g., for nw), and whether it's really nw, and model_file_name
    """
    rtn_nw_db_status = ""  # presume not northwind
    rtn_abs_db_url = project.db_url

    # SQL/Server urls make VScode fail due to '?', so unfortunate work-around... (better: internalConsole)
    if rtn_abs_db_url.startswith('{install}'):
        install_db = str(Path(get_api_logic_server_dir()).joinpath('database'))
        rtn_abs_db_url = rtn_abs_db_url.replace('{install}', install_db)
    if rtn_abs_db_url.startswith('SqlServer-arm'):
        pass
    
    """
    per this: https://stackoverflow.com/questions/69950871/sqlalchemy-and-sqlite3-error-if-database-file-does-not-exist
    I would like to set URL like this to avoid creating empty db, but it fails
    SQLALCHEMY_DATABASE_URI = 'sqlite:///file:/Users/val/dev/servers/ApiLogicProject/database/db.sqlite'  # ?mode=ro&uri=true'
    the file: syntax fails, though "current versions" should work:
    https://docs.sqlalchemy.org/en/14/dialects/sqlite.html#uri-connections
    """

    url_to_process = project.db_url
    if is_auth:
        url_to_process = project.auth_db_url
    if url_to_process in [project.default_db, "", "nw", "sqlite:///nw.sqlite"]:     # nw-gold:      default sample
        rtn_abs_db_url = f'sqlite:///{str(project.api_logic_server_dir_path.joinpath("database/nw-gold.sqlite"))}'
        rtn_nw_db_status = "nw-"  # api_logic_server_dir_path
        # see also create_project_with_nw_samples for overlaying other project files
        log.debug(f'{msg} from: {rtn_abs_db_url}')  # /Users/val/dev/ApiLogicServer/api_logic_server_cli/database/nw-gold.sqlite
        # if url_to_process == "sqlite:///nw.sqlite":
        #     log.info('.. using installed nw sample database')
    elif url_to_process == "nw-":                                           # nw:           just in case
        rtn_abs_db_url = f'sqlite:///{str(project.api_logic_server_dir_path.joinpath("database/nw-gold.sqlite"))}'
        rtn_nw_db_status = "nw-"
    elif url_to_process == "nw--":                                           # nw:           unused - avoid
        rtn_abs_db_url = f'sqlite:///{str(project.api_logic_server_dir_path.joinpath("database/nw.sqlite"))}'
        rtn_nw_db_status = "nw--"
    elif url_to_process in ["nw+", "sqlite:///nw+.sqlite"]:                  # nw-gold-plus: with customizations
        rtn_abs_db_url = f'sqlite:///{str(project.api_logic_server_dir_path.joinpath("database/nw-gold.sqlite"))}'
        rtn_nw_db_status = "nw+"
        log.debug(f'{msg} from: {rtn_abs_db_url}')
    elif url_to_process == "auth" or url_to_process == "authorization" or url_to_process == "add-auth":
        rtn_abs_db_url = f'sqlite:///{str(project.api_logic_server_dir_path.joinpath("prototypes/base/database/authentication_db.sqlite"))}'
    elif url_to_process == "chinook":
        rtn_abs_db_url = f'sqlite:///{str(project.api_logic_server_dir_path.joinpath("database/Chinook_Sqlite.sqlite"))}'
    elif url_to_process == "todo" or url_to_process == "todos":
        rtn_abs_db_url = f'sqlite:///{str(project.api_logic_server_dir_path.joinpath("database/todos.sqlite"))}'
    elif  url_to_process == "new":
        rtn_abs_db_url = f'sqlite:///{str(project.api_logic_server_dir_path.joinpath("database/new.sqlite"))}'
    elif  url_to_process == "table_filters_tests":
        rtn_abs_db_url = f'sqlite:///{str(project.api_logic_server_dir_path.joinpath("database/table_filters_tests.sqlite"))}'
    elif url_to_process == "classicmodels":
        rtn_abs_db_url = f'sqlite:///{str(project.api_logic_server_dir_path.joinpath("database/classicmodels.sqlite"))}'
    elif url_to_process == "allocation":
        rtn_abs_db_url = f'sqlite:///{str(project.api_logic_server_dir_path.joinpath("database/allocation.sqlite"))}'
    elif url_to_process == "BudgetApp":
        rtn_abs_db_url = f'sqlite:///{str(project.api_logic_server_dir_path.joinpath("database/BudgetApp.sqlite"))}'
    elif url_to_process in ["shipping", "Shipping"]:
        rtn_abs_db_url = f'sqlite:///{str(project.api_logic_server_dir_path.joinpath("database/shipping.sqlite"))}'
    elif url_to_process == "basic_demo":
        rtn_abs_db_url = f'sqlite:///{str(project.api_logic_server_dir_path.joinpath("database/basic_demo.sqlite"))}'
    elif url_to_process.startswith('sqlite:///'):
        if url_to_process == 'sqlite:///sample_ai.sqlite':  # work-around - VSCode run config arg parsing (dbviz STRESS)
            rtn_abs_db_url = url_to_process
            db_path = Path(rtn_abs_db_url)
            if db_path.exists():
                pass # file exists
            else:
                rtn_abs_db_url = f'sqlite:///{str(project.api_logic_server_dir_path.joinpath("prototypes/sample_ai/database/chatgpt/sample_ai.sqlite"))}'
                # log.info('.. using installed nw sample database')
        elif url_to_process == 'sqlite:///sample_ai_items.sqlite':  # same as above, but with Items for demo
            rtn_abs_db_url = url_to_process
            db_path = Path(rtn_abs_db_url)
            if db_path.exists():
                pass # file exists
            else:
                rtn_abs_db_url = f'sqlite:///{str(project.api_logic_server_dir_path.joinpath("prototypes/sample_ai/database/chatgpt/sample_ai_items.sqlite"))}'
                # log.info('.. using installed nw sample database')
        else:  # for win, might be: sqlite:////C:\\Users\\val\\dev\\ApiLogicServer\\ApiLogicServer-dev\\org_git\\ApiLogicServer-src\\api_logic_server_cli\\database\\mcp.sqlite
            url = url_to_process[10: len(url_to_process)]
            if url_to_process.startswith('sqlite:////c:'):
                url = url_to_process[11: len(url_to_process)]
            rtn_abs_db_url = abspath(url)
            rtn_abs_db_url = 'sqlite:///' + rtn_abs_db_url
            pass
    elif url_to_process == 'sqlsvr-sample':  # work-around - VSCode run config arg parsing
        rtn_abs_db_url = 'mssql+pyodbc://sa:Posey3861@localhost:1433/SampleDB?driver=ODBC+Driver+18+for+SQL+Server&trusted_connection=no&Encrypt=no'
    elif url_to_process == 'sqlsvr-nwlogic':  # work-around - VSCode run config arg parsing
        rtn_abs_db_url = 'mssql+pyodbc://sa:Posey3861@localhost:1433/nwlogic?driver=ODBC+Driver+18+for+SQL+Server&trusted_connection=no&Encrypt=no'
    elif url_to_process == 'sqlsvr-nw':  # work-around - VSCode run config arg parsing
        rtn_abs_db_url = 'mssql+pyodbc://sa:Posey3861@localhost:1433/NORTHWND?driver=ODBC+Driver+18+for+SQL+Server&trusted_connection=no&Encrypt=no'

    elif url_to_process == 'sqlsvr-nw-docker':  # work-around - VSCode run config arg parsing
        rtn_abs_db_url = 'mssql+pyodbc://sa:Posey3861@HOST_IP:1433/NORTHWND?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=no'
        rtn_abs_db_url = 'mssql+pyodbc://sa:Posey3861@HOST_IP:1433/NORTHWND?driver=ODBC+Driver+18+for+SQL+Server&trusted_connection=no&Encrypt=no'
        host_ip = "localhost"  # ApiLogicServer create  --project_name=/localhost/sqlsvr-nw-docker --db_url=sqlsvr-nw-docker
        if os.getenv('HOST_IP'):
            host_ip = os.getenv('HOST_IP')  # type: ignore # type: str
        rtn_abs_db_url = rtn_abs_db_url.replace("HOST_IP", host_ip)
    elif url_to_process == 'sqlsvr-nw-docker-arm':  # work-around - VSCode run config arg parsing
        rtn_abs_db_url = 'mssql+pyodbc://sa:Posey3861@10.0.0.77:1433/NORTHWND?driver=ODBC+Driver+18+for+SQL+Server&trusted_connection=no&Encrypt=no'
        host_ip = "10.0.0.77"  # ApiLogicServer create  --project_name=/localhost/sqlsvr-nw-docker --db_url=sqlsvr-nw-docker-arm
        if os.getenv('HOST_IP'):
            host_ip = os.getenv('HOST_IP')  # type: ignore # type: str
        rtn_abs_db_url = rtn_abs_db_url.replace("HOST_IP", host_ip)
    elif url_to_process == 'oracle-hr':  # work-around - VSCode run config arg parsing (dbviz HR)
        rtn_abs_db_url = 'oracle+oracledb://hr:tiger@localhost:1521/?service_name=ORCL'
        host_ip = "10.0.0.77"  # ApiLogicServer create  --project_name=/localhost/sqlsvr-nw-docker --db_url=sqlsvr-nw-docker-arm
        if os.getenv('HOST_IP'):
            host_ip = os.getenv('HOST_IP')  # type: ignore # type: str
        rtn_abs_db_url = rtn_abs_db_url.replace("HOST_IP", host_ip)
    elif url_to_process == 'oracle-stress':  # work-around - VSCode run config arg parsing (dbviz STRESS)
        rtn_abs_db_url = 'oracle+oracledb://stress:tiger@localhost:1521/?service_name=ORCL'
        host_ip = "10.0.0.77"  # ApiLogicServer create  --project_name=/localhost/sqlsvr-nw-docker --db_url=sqlsvr-nw-docker-arm
        if os.getenv('HOST_IP'):
            host_ip = os.getenv('HOST_IP')  # type: ignore # type: str
        rtn_abs_db_url = rtn_abs_db_url.replace("HOST_IP", host_ip)

    model_file_name = "models.py"
    if project.bind_key != "":
        model_file_name = project.bind_key + "_" + "models.py"
    return rtn_abs_db_url, rtn_nw_db_status, model_file_name


def get_api_logic_server_dir() -> str:
    """
    :return: ApiLogicServer dir, eg, ...ApiLogicServer/ApiLogicServer-dev/org_git/ApiLogicServer-src/api_logic_server_cli
    """
    path = Path(__file__)
    parent_path = path.parent
    parent_path = parent_path.parent
    return str(parent_path)

def windows_path_fix(dir_str: str) -> str:
    """ idiotic fix for windows (use 4 slashes to get 1) """
    return dir_str.replace('\\', '\\\\')

def get_config(search_for: str, in_file: str) -> str:
    """ returns value of <search_for> in <in_file> """
    with open(Path(in_file), 'r+') as fp:
        file_lines = fp.readlines()  # lines is list of lines, each element '...\n'
        found = False
        insert_line = 0
        for each_line in file_lines:
            if search_for in each_line:
                found = True
                break
            insert_line += 1
        if not found:
            raise Exception(f'Internal error - unable to find insert:\n'
                            f'.. seeking {search_for}\n'
                            f'.. in {in_file}')
        return file_lines[insert_line].split('=')[1].strip().replace("'","",2)

# genai_core/fs_utils.py


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)

def write_file(path, content):
    ensure_dir(os.path.dirname(path))
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)

def read_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()
    
def does_file_contain(search_for: str, in_file: str) -> bool:
    """ returns True if <search_for> is <in_file> """
    with open(Path(in_file), 'r+', encoding="utf-8") as fp:
        file_lines = fp.readlines()  # lines is list of lines, each element '...\n'
        found = False
        insert_line = 0
        for each_line in file_lines:
            if search_for in each_line:
                found = True
                break
        return found

def replace_string_in_file(search_for: str, replace_with: str, in_file: str):
    with open(Path(in_file), 'r', encoding="utf-8") as file:
        file_data = file.read()
        file_data = file_data.replace(search_for, replace_with)
    with open(in_file, 'w', encoding="utf-8") as file:
        file.write(file_data)

def assign_value_to_key_in_file(key: str, value: any, in_file: str):
    with open(Path(in_file), 'r', encoding="utf-8") as file:
        file_data = file.read()
        lines = file_data.split("\n")
        count = 1
        for i in range(len(lines)):
            if lines[i].startswith(key) and count > 0:
                count -= 1
                if value in [True, False]:
                    lines[i] = f"{key} = {value}"
                else:
                   lines[i] = f"{key} = '{value}'"
        file_data = "\n".join(lines)
    with open(in_file, 'w', encoding="utf-8") as file:
        file.write(file_data)


def insert_lines_at(lines: str, at: str, file_name: str, after: bool = False):
    """ insert <lines> into file_name after line with <str> """
    with open(Path(file_name), 'r+', encoding="utf-8") as fp:
        file_lines = fp.readlines()  # lines is list of lines, each element '...\n'
        found = False
        insert_line = 0
        for each_line in file_lines:
            if at in each_line:
                found = True
                break
            insert_line += 1
        if not found:
            raise Exception(f'Internal error - unable to find insert:\n'
                            f'.. seeking {at}\n'
                            f'.. in {file_name}')
        if after:
            insert_line = insert_line + 1
        file_lines.insert(insert_line, lines)  # you can use any index if you know the line index
        fp.seek(0)  # file pointer locates at the beginning to write the whole file again
        fp.writelines(file_lines)  # write whole list again to the same file


def find_valid_python_name() -> str:
    '''
        sigh.  On *some* macs, python fails so we must use python3.
        
        return 'python3' in this case
    '''
    python3_worked = False
    try:
        result_b = subprocess.check_output('python --version', shell=True, stderr=subprocess.STDOUT)
    except Exception as e:
        python3_worked = False
        try:
            result_b = subprocess.check_output('python3 --version', shell=True, stderr=subprocess.STDOUT)
        except Exception as e1:
            python3_worked = False
        python3_worked = True
    if python3_worked:
        return "python3"
    else:
        return "python"


def run_command(cmd: str, env=None, msg: str = "", new_line: bool=False, 
                project: Project = None, cwd: str = None) -> str:
    """ run shell command

    :param cmd: string of command to execute
    :param env:
    :param msg: optional message (no-msg to suppress)
    :return:
    """
    if cmd.startswith('python'):
        valid_python_name = find_valid_python_name()
        cmd = cmd.replace("python", valid_python_name)
    log_msg = ""
    if msg != "Execute command:":
        log_msg = msg + " with command:"
    if msg == "no-msg":
        log_msg = ""
    else:
        log.debug(f'{log_msg} {cmd}')
    if new_line:
        log.debug("")

    use_env = env
    if env is None:
        project_dir = get_api_logic_server_dir()
        python_path = str(project_dir) + "/venv/lib/python3.9/site_packages"  # FIXME this cannot be hard-coded
        use_env = os.environ.copy()
        # log.debug("\n\nFixing env for cmd: " + cmd)
        if hasattr(use_env, "PYTHONPATH"):
            use_env["PYTHONPATH"] = python_path + ":" + use_env["PYTHONPATH"]  # eg, /Users/val/dev/ApiLogicServer/venv/lib/python3.9
            # log.debug("added PYTHONPATH: " + str(use_env["PYTHONPATH"]))
        else:
            use_env["PYTHONPATH"] = python_path
            # log.debug("created PYTHONPATH: " + str(use_env["PYTHONPATH"]))
    cmd_to_run = cmd
    if cmd.startswith("charm"):
        # export PYCHARM_PYTHON_PATH=/Users/val/dev/ApiLogicServer/ApiLogicServer-dev/build_and_test/ApiLogicServer/venv/bin/python && charm ai5
        # export PYCHARM_PYTHON_PATH=/Users/val/dev/ApiLogicServer/ApiLogicServer-dev/build_and_test/ApiLogicServer/venv/bin/python && charm ../../../servers/demo

        defaultInterpreterPath_str = str(project.defaultInterpreterPath)
        cmd_to_run = f'export PYCHARM_PYTHON_PATH={defaultInterpreterPath_str} && {cmd}'
    use_env_debug = False  # not able to get this working
    if use_env_debug:
        result_b = subprocess.check_output(cmd_to_run, shell=True, env=use_env)
    else:
        result_b = subprocess.check_output(cmd_to_run, shell=True, cwd=cwd) # , stderr=subprocess.STDOUT)  # causes hang on docker
        log.debug(f'{log_msg} {cmd_to_run}')
    result = str(result_b)  # b'pyenv 1.2.21\n'  # this code never gets reached when running app...
    result = result[2: len(result) - 3]
    tab_to = 20 - len(cmd)
    spaces = ' ' * tab_to
    if msg == "no-msg":
        pass
    elif result != "" and result != "Downloaded the skeleton app, good coding!":
        log.debug(f'{log_msg} {cmd_to_run} result: {spaces}{result}')
    return result.replace('\\n','\n')


SAMPLES_ZIP = 'samples.zip'
""" The built package ships prototypes/manager/samples as one zip (see setup.py), because
the unzipped paths (up to ~170 chars) plus the install prefix
(<venv>\\Lib\\site-packages\\api_logic_server_cli\\prototypes\\manager\\) exceed Windows MAX_PATH (260)
for users without LongPathsEnabled. A source checkout (pip -e) has the plain samples/ folder, no zip. """


def extract_samples_zip(zip_path: Path, to_dir: Path):
    """ Expand samples.zip (entries are 'samples/...') into to_dir, restoring the exec bit (run.sh etc.).

    Overlay semantics, same as the shutil.copytree(dirs_exist_ok=True) it replaces:
    existing files are overwritten, extra files are left alone.
    """
    import zipfile
    try:
        with zipfile.ZipFile(zip_path) as zf:
            for info in zf.infolist():
                target = zf.extract(info, to_dir)
                mode = info.external_attr >> 16
                if mode & 0o111 and not info.is_dir() and os.name != 'nt':
                    os.chmod(target, mode & 0o777)
    except (OSError, zipfile.BadZipFile) as e:
        hint = ""
        if os.name == 'nt':
            hint = ("\n  Windows max path (260) may be exceeded - use a shorter folder for the Manager, or enable long paths:"
                    "\n  reg add HKLM\\SYSTEM\\CurrentControlSet\\Control\\FileSystem /v LongPathsEnabled /t REG_DWORD /d 1 /f  (admin)")
        raise OSError(f"Could not extract {zip_path} into {to_dir}: {e}{hint}") from e


def copy_manager_prototype(from_dir: Path, to_dir: Path):
    """ Deep copy prototypes/manager -> to_dir (overlay), expanding samples.zip into to_dir/samples.

    Used wherever the manager prototype is copied (manager.py, genai.py).
    A source checkout has samples/ and no zip: plain copy, as before.
    """
    shutil.copytree(src=from_dir, dst=to_dir, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns(SAMPLES_ZIP))
    samples_zip = Path(from_dir) / SAMPLES_ZIP
    if samples_zip.exists():
        extract_samples_zip(zip_path=samples_zip, to_dir=Path(to_dir))
    return to_dir


def recursive_overwrite(src, dest, ignore=None):
    """
    copyTree, with overwrite
    thanks: https://stackoverflow.com/questions/12683834/how-to-copy-directory-recursively-in-python-and-overwrite-all
    """
    if os.path.isdir(src):
        if not os.path.isdir(dest):
            os.makedirs(dest)
        files = os.listdir(src)
        if ignore is not None:
            ignored = ignore(src, files)
        else:
            ignored = set()
        for f in files:
            if f not in ignored:
                recursive_overwrite(os.path.join(src, f),
                                    os.path.join(dest, f),
                                    ignore)
    else:
        shutil.copyfile(src, dest)

def find_replace_recursive(directory, find, replace, filePattern):
    """

    find_replace_recursive("some_dir", "find this", "replace with this", "*.txt")

    thanks: https://stackoverflow.com/questions/4205854/recursively-find-and-replace-string-in-text-files

    Args:
        directory (_type_): _description_
        find (_type_): _description_
        replace (_type_): _description_
        filePattern (_type_): _description_
    """
    for path, dirs, files in os.walk(os.path.abspath(directory)):
        for filename in fnmatch.filter(files, filePattern):
            filepath = os.path.join(path, filename)
            with open(filepath) as f:
                s = f.read()
            s = s.replace(find, replace)
            with open(filepath, "w") as f:
                f.write(s)


# -- moved from genai/genai_svcs.py (neutral-llm): shared by core project creation, not AI-specific --

from typing import List

def get_manager_path(project: object = None) -> Path:
    """ Checks cwd, parent, and grandparent for system/genai

    * Possibly could add cli arg later

    Args:
        project: instance of Project - best practice is caller provides, so can use install loc if cannot find manager

    Returns:
        Path: Manager path (contains system/genai)
    """

    if project is not None:
        result_path = project.manager_path
        check_system_genai = result_path.joinpath('system/genai/temp')    
        if check_system_genai.exists():
            return result_path
        return result_path # todo - verify what this does (should not occur)

    result_path = Path(os.getcwd())  # normal case - project at manager root
    check_system_genai = result_path.joinpath('system/genai/temp')    
    if check_system_genai.exists():
        return result_path
    
    result_path = result_path.parent  # try pwd parent
    check_system_genai = result_path.joinpath('system/genai/temp')
    if check_system_genai.exists():
        return result_path
    
    result_path = result_path.parent  # try pwd grandparent
    check_system_genai = result_path.joinpath('system/genai/temp')
    if check_system_genai.exists():
        return result_path
    
    result_path = result_path.parent 
    check_system_genai = result_path.joinpath('system/genai/temp')
    if check_system_genai.exists():
        return result_path
    
    result_path = result_path.parent  
    check_system_genai = result_path.joinpath('system/genai/temp')
    if check_system_genai.exists():
        return result_path
    
    result_path = result_path.parent  
    check_system_genai = result_path.joinpath('system/genai/temp')
    if check_system_genai.exists():
        return result_path

    result_path = result_path.parent  # try ancestors - this is for import testing
    check_system_genai = result_path.joinpath('system/genai/temp')

    if not check_system_genai.exists():
        check_system_genai.exists(), f"Manager Directory not found and APILOGICSERVER_HOME not set: {check_system_genai}"
    return result_path


def remove_als_from_models_py(file_path, safrs_basex: bool = True) -> List[str]:
    """ 
    convert als model.py to non-als (returns lines[]) - remove:
     * SAFRSBaseX (iff safrs_basex), and 
     * checksum @json attrs


    this code courtesy of @jamesdavidmiller/Copilot
    """
    with open(file_path, 'r') as file:
        lines = file.readlines()

    start_marker = '@json'
    end_marker = 'S_CheckSum'
    inside_markers = False
    result_lines = []

    for line in lines:
        if start_marker in line:
            inside_markers = True
        if not inside_markers:
            out_line = line
            if safrs_basex:
                if 'import SAFRSBaseX' in line:
                    debug_string = "good breakpoint - SAFRSBaseX"
                    out_line = '# ' + line
                else:
                    out_line = line.replace('SAFRSBaseX, ', '')
            result_lines.append(out_line)
        if end_marker in line:
            inside_markers = False

    return result_lines
