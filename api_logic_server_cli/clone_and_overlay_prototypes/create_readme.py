from api_logic_server_cli.cli_args_project import Project
from pathlib import Path
import sqlalchemy
from sqlalchemy.orm import Session
from sqlalchemy.ext.declarative import declarative_base
import logging
import importlib.util
from api_logic_server_cli.create_from_model import api_logic_server_utils as api_logic_server_utils
from shutil import copyfile
import shutil, os
import create_from_model.api_logic_server_utils as create_utils

log = logging.getLogger('create_from_model.model_creation_services')

def read_mgr_readme(project: Project) -> list[tuple[str, str]]:
    """ reads Docs/docs/Manager-readme.md from git

    Front matter may be delimited either by '---' (YAML style) or by
    '<!--' / '-->' (HTML comment style, current in Manager-readme.md) - both are recognized.
    """
    if isinstance(project, Path):
        project_path = project
    else:
        project_path = project.project_directory_path

    docs_path = Path(create_utils.get_api_logic_server_dir()).parent.parent
    from_doc_file_path = docs_path.joinpath(f'Docs/docs/Manager-readme.md')

    import requests
    file_src = f"https://raw.githubusercontent.com/ApiLogicServer/Docs/main/docs/Manager-readme.md"
    readme_data = None
    try:
        r = requests.get(file_src)  # , params=params)
        if r.status_code == 200:
            readme_data = r.content.decode('utf-8')
    except requests.exceptions.ConnectionError as conerr: 
        # without this, windows fails if network is down
        pass    # just fall back to using the pip-installed version
    except Exception as e:     # do NOT fail 
        log.error(f'Demo Readme Creation from Git (docs) Failed (often due to illegal characters): {e}')
        pass    # just fall back to using the pip-installed version
    if readme_data is None and from_doc_file_path.exists():
        with open(from_doc_file_path, 'r') as f:
            readme_data = f.read()
    # first few lines are front-matter - return only the ones containing 'demo'
    if readme_data is None:
        return []
    lines = readme_data.splitlines()
    in_front_matter = False
    result: list[tuple[str, str]] = []
    for line in lines:
        stripped = line.strip()
        if stripped in ('---', '<!--'):
            if not in_front_matter:
                in_front_matter = True
                continue
            else:
                break   # end of front-matter (closing ---)
        if stripped == '-->':
            break   # end of front-matter (closing --> for HTML-comment style)
        if in_front_matter and ':' in stripped and 'demo' in stripped:
            key, _, value = stripped.partition(':')
            result.append((key.strip(), value.strip()))
            log.debug(f".. .. ..Parsed front-matter: '{key.strip()}' -> '{value.strip()}'")
    return result


def create_readme(project: Project, api_logic_server_dir_str: str):
    """ 
    Demo Projects have specific readme's - copy them into project<br>
    Called from main driver (api_logic_server_cli/api_logic_server) create_project_and_overlay_prototypes()<br>

    Manager_readme contains front-matter like this, that maps demo name to its readme:<br>
    demo_customs: Customs-readme
    demo_customs_surtax: Customs-readme-surtax
    demo_kafka: Sample-Integration
    demo_allo: Sample_Allo_Dept_GL_readme
    demo_ai_rules: Sample-ai-rules
    demo_mcp_send: Sample-Basic-Demo-MCP-Send-Email
    demo_eai: Sample-Basic-EAI
    demo_vibe: Sample-Basic-Demo-Vibe
    demo_copilot_mcp_discovery: Sample-ai-mcp
    basic_demo: Sample-Basic-Demo
    """
    log.debug(f".. ..Copy in readme for {project.project_name_last_node}")
    demo_readme_list = read_mgr_readme(project=project)
    
    # Sort by demo_name length descending - check more specific names first
    # e.g., "basic_demo_mcp" before "basic_demo" to avoid incorrect startswith() matches
    demo_readme_list = sorted(demo_readme_list, key=lambda x: len(x[0]), reverse=True)
    
    # DEBUG: Show what we're checking
    log.debug(f".. ..Checking project '{project.project_name_last_node}' against demo list: {demo_readme_list}")

    demo_created = False
    for demo_name, demo_readme in demo_readme_list:
        if project.project_name_last_node.startswith(demo_name): 
            os.rename(project.project_directory_path / 'readme.md', project.project_directory_path / 'readme_standard.md')
            create_utils.copy_md(project = project, from_doc_file = f"{demo_readme}.md", to_project_file = "readme.md")
            demo_created = True
            log.debug(f".. ..Project name {project.project_name_last_node} matched {demo_name}, created {demo_readme}")
            break
    if not demo_created:
        pass
        log.debug(f".. ..No matching demo readme found for {project.project_name_last_node}\ndemo_readme_list={demo_readme_list}")

    if project.project_name_last_node.startswith('demo_eai'):
        proto_dir = Path(api_logic_server_dir_str).joinpath('prototypes/demo_eai')
        if proto_dir.exists():
            log.debug(f".. ..Overlaying demo_eai prototype for {project.project_name_last_node}")
            shutil.copytree(str(proto_dir), project.project_directory, dirs_exist_ok=True)
        else:
            log.warning(f".. ..demo_eai prototype not found at {proto_dir}")

    if project.project_name_last_node.startswith('basic_demo'):
        proto_dir = Path(api_logic_server_dir_str).joinpath('prototypes/basic_demo')
        if proto_dir.exists():
            log.debug(f".. ..Overlaying basic_demo prototype for {project.project_name_last_node}")
            # The prototype has README.md; on case-insensitive filesystems (macOS, Windows) it
            # overwrites the demo-specific readme.md copied above (basic_demo_rfi got basic_demo's readme).
            ignore = shutil.ignore_patterns('README.md') if demo_created else None
            shutil.copytree(str(proto_dir), project.project_directory, dirs_exist_ok=True, ignore=ignore)
        else:
            log.warning(f".. ..basic_demo prototype not found at {proto_dir}")

TLDR_MARKER = "TLDR_GENERATED"
""" in the readme's TL;DR while its text is the one create wrote; "implement reqs" (or the user) removes it """


def _database_name(db_url: str) -> str:
    """ a name for the database, never the url itself (it can carry a user and password) """
    import re
    if not db_url:
        return "the database"
    if "://" not in db_url:                     # an abbreviation, eg basic_demo, nw
        return db_url
    tail = db_url.split("?")[0].rstrip("/").split("/")[-1]
    tail = re.sub(r'\.(sqlite|sqlite3|db)$', '', tail)
    return tail or "the database"


def _table_list(tables: list) -> str:
    names = sorted(tables)
    if len(names) > 8:
        return ", ".join(names[:7]) + f" and {len(names) - 7} more"
    return ", ".join(names)


def fill_tldr(project: Project, tables: list):
    """ Fill the readme's TL;DR from the database, while it is still the generated one (TLDR_MARKER present).

    Called after the models are built (create, and rebuild-from-database), so the table list is current.
    Touches readme.md and readme_standard.md: a demo readme fetched from Docs has its own TL;DR and no marker,
    so it is left alone; From Requirements and "implement reqs" replace "What it is" and remove the marker.
    The same TL;DR is shown by the Admin App's home page and opens the Requirements Traceability Report.
    """
    import re
    db_name = _database_name(getattr(project, "db_url", ""))
    db_phrase = "its database" if db_name in ("db", "the database") else f"the `{db_name}` database"   # db: database/db.sqlite (rebuild)
    what = (f"**What it is:** an API and Admin App for {db_phrase}"
            + (f": {_table_list(tables)}." if tables else "."))
    how = ("**How it's created:** created by `genai-logic create` from the database; see "
           "[project_creation_report.md](docs/requirements/project_creation_report.md).")
    for name in ("readme.md", "readme_standard.md"):
        path = Path(project.project_directory_path) / name
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        m = re.search(r'^<blockquote>\s*$.*?^</blockquote>', text, re.S | re.M)   # own line: the header comment mentions <blockquote>
        if not m or TLDR_MARKER not in m.group(0):
            continue
        block = m.group(0)
        block = re.sub(r'^\*\*What it is:\*\*.*$', lambda _: what, block, count=1, flags=re.M)
        block = re.sub(r"^\*\*How it's created:\*\*.*$", lambda _: how, block, count=1, flags=re.M)
        path.write_text(text[:m.start()] + block + text[m.end():], encoding="utf-8")
        log.debug(f".. ..Filled the TL;DR in {name}: {what}")
