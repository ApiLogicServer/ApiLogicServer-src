"""
Help and suggestions for the Admin App's pages, one file per table (see ui/admin/help/readme.md):

    ui/admin/help/Order.md               how to use the page       (Markdown: sections "# List page" and "# Record page")
    ui/admin/suggestions/Order.yaml      what should change, and what was decided

People edit both in the Admin App's side panel; they are files, so they are in git, and an AI can read them.

Help is always shown.  Editing is for development: it needs APILOGICPROJECT_ADMIN_EDIT = true and APILOGICPROJECT_ENV = dev
(config/default.env).  Otherwise the saving and suggestion services do not exist.  In a cluster, each server has its own disk,
so a save would reach just one of them, and be lost at the next deploy.

With security on: anyone signed in can suggest; only APILOGICPROJECT_ADMIN_EDIT_ROLE (default sa) edits help and decides.

curl http://localhost:5656/page_help/Order
"""
import hashlib
import logging
import os
import re
import subprocess
import threading
from datetime import date
from pathlib import Path

import yaml
from flask import jsonify, request

app_logger = logging.getLogger(__name__)

PAGES = {"list": "List page", "record": "Record page"}
STATUSES = ("Open", "Accepted", "Declined", "Done")
MAX_TEXT = 50_000
_save_lock = threading.Lock()


class Refused(Exception):
    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.status = status


def split_help(text: str) -> dict:
    """ {"list": ..., "record": ...}.  A file with neither heading is for both pages. """
    found = {}
    page, lines, fenced = None, {"list": [], "record": [], None: []}, False
    headings = {title.lower(): name for name, title in PAGES.items()}
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            fenced = not fenced
        heading = None if fenced else re.match(r"^#\s+(.+?)\s*#*\s*$", line)
        if heading and heading.group(1).lower() in headings:
            page = headings[heading.group(1).lower()]
            found[page] = True
        else:
            lines[page].append(line)
    before = "\n".join(lines[None]).strip()                 # text above the first heading: on both pages
    return {name: "\n\n".join(part for part in (before, "\n".join(lines[name]).strip()) if part) for name in PAGES}


def join_help(pages: dict) -> str:
    return "\n\n".join(f"# {title}\n\n{pages[name].strip()}" for name, title in PAGES.items() if pages[name].strip()) + "\n"


def _version(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()[:16]


def _write(path: Path, content: str):
    """ all or nothing: a reader never sees half a file """
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(content, encoding="utf-8")
    os.replace(temporary, path)


def add_service(app, api, project_dir, swagger_host: str, PORT: str, method_decorators=[]):
    from config.config import Config
    from security.system.authorization import Security

    admin_dir = Path(project_dir).joinpath("ui/admin")
    editing = (os.getenv("APILOGICPROJECT_ADMIN_EDIT", "").strip().lower() in ("1", "true", "yes", "on")
               and Config.APILOGICPROJECT_ENV == "dev")
    edit_role = os.getenv("APILOGICPROJECT_ADMIN_EDIT_ROLE", "").strip() or "sa"
    known = {"at": None, "tables": set()}

    def check_table(table: str):
        """ only a table the Admin App shows: so a request cannot name any other file """
        files = sorted(admin_dir.glob("*.yaml"))
        at = [(each.name, each.stat().st_mtime_ns) for each in files]
        if known["at"] != at:
            tables = set()
            for each in files:
                try:
                    for name, resource in ((yaml.safe_load(each.read_text(encoding="utf-8")) or {}).get("resources") or {}).items():
                        tables.add(str(name))
                except Exception as e:                      # a bad yaml has its own message, in the app
                    app_logger.debug(f"page_help: cannot read {each}: {e}")
            known.update(at=at, tables=tables)
        if table not in known["tables"] or not re.fullmatch(r"\w+", table):
            raise Refused(f"There is no page for {table}", 404)

    def sign_in(needed: bool) -> bool:
        """ is someone signed in?  (security off: everyone counts as signed in) """
        if not Config.SECURITY_ENABLED:
            return True
        from flask_jwt_extended import verify_jwt_in_request
        try:
            signed_in = verify_jwt_in_request(optional=True) is not None
        except Exception:                                   # an expired or bad token
            signed_in = False
        if needed and not signed_in:
            raise Refused("Please log in", 401)
        return signed_in

    def is_editor() -> bool:
        return not Config.SECURITY_ENABLED or (sign_in(False) and Security.current_user_has_role(edit_role))

    def check_editor():
        sign_in(True)
        if not is_editor():
            raise Refused(f"Only the role {edit_role} can do this", 403)

    def text_of(body: dict, name: str, required: bool = False) -> str:
        value = body.get(name) or ""
        if not isinstance(value, str) or len(value) > MAX_TEXT:
            raise Refused(f"{name} must be text, up to {MAX_TEXT:,} characters")
        if required and not value.strip():
            raise Refused(f"Please enter a {name}")
        return value.replace("\r\n", "\n").strip()

    def page_of(body: dict) -> str:
        if body.get("page") not in PAGES:
            raise Refused("page must be list or record")
        return body["page"]

    def body_of() -> dict:
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            raise Refused("Send JSON")
        return body

    def answer(handler):
        try:
            return jsonify(handler())
        except Refused as e:
            return jsonify({"message": str(e)}), e.status

    def uncommitted():
        """ how many help and suggestion files git has not saved; None if the project is not in git """
        try:
            found = subprocess.run(["git", "status", "--porcelain", "-uall", "--", "help", "suggestions"], cwd=admin_dir,
                                   capture_output=True, text=True, timeout=3)
            return len(found.stdout.splitlines()) if found.returncode == 0 else None
        except Exception:
            return None

    def read_help(table: str) -> dict:
        path = admin_dir.joinpath("help", f"{table}.md")
        content = path.read_text(encoding="utf-8") if path.is_file() else ""
        return {"exists": bool(content.strip()), "version": _version(content), "pages": split_help(content)}

    @app.route("/page_help", methods=["GET"])
    def all_page_help():
        """ which pages have help.  The app asks once, at the start, so it knows where to show the panel before it draws a page """
        def get():
            files = sorted(admin_dir.joinpath("help").glob("*.md"))
            pages = {each.stem: [name for name, text in read_help(each.stem)["pages"].items() if text] for each in files if each.stem != "readme"}
            return {"editing": editing, "pages": pages}
        return answer(get)

    @app.route("/page_help/<table>", methods=["GET"])
    def page_help(table):
        """ a table's help text, and what this user may do """
        def get():
            check_table(table)
            found = {**read_help(table), "editing": editing}
            if editing:
                found.update(can_edit=is_editor(), uncommitted=uncommitted())
            return found
        return answer(get)

    if not editing:
        return

    @app.route("/page_help/<table>", methods=["PUT"])
    def save_page_help(table):
        """ {"page": "list", "text": "Markdown", "version": as read} """
        def put():
            check_editor()
            check_table(table)
            body = body_of()
            page, text = page_of(body), text_of(body, "text")
            with _save_lock:
                now = read_help(table)
                if body.get("version") != now["version"]:
                    raise Refused("Someone else changed this help while you were editing. Copy your text, cancel, and try again", 409)
                pages = {**now["pages"], page: text}
                path = admin_dir.joinpath("help", f"{table}.md")
                if any(pages.values()):
                    _write(path, join_help(pages))
                elif path.is_file():
                    path.unlink()
            app_logger.info(f"Help saved: ui/admin/help/{table}.md, {PAGES[page]}, by {Security.current_user_name()}")
            return read_help(table)
        return answer(put)

    def suggestions_path(table: str) -> Path:
        return admin_dir.joinpath("suggestions", f"{table}.yaml")

    def read_suggestions(table: str) -> list:
        path = suggestions_path(table)
        try:
            found = yaml.safe_load(path.read_text(encoding="utf-8")) if path.is_file() else []
        except yaml.YAMLError as e:
            raise Refused(f"ui/admin/suggestions/{table}.yaml cannot be read: {e}", 500)
        if not isinstance(found or [], list) or any(not isinstance(each, dict) for each in found or []):
            raise Refused(f"ui/admin/suggestions/{table}.yaml must be a list of suggestions", 500)
        return found or []

    def write_suggestions(table: str, suggestions: list):
        class Dumper(yaml.SafeDumper):
            pass
        # several lines read best as a block, in git too
        Dumper.add_representer(str, lambda dumper, value: dumper.represent_scalar(
            "tag:yaml.org,2002:str", value, style="|" if "\n" in value else None))
        _write(suggestions_path(table), yaml.dump(suggestions, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=120))

    def for_client(suggestions: list) -> dict:
        return {"suggestions": [{**{k: (str(v) if v is not None else "") for k, v in each.items()},
                                 "version": _version(repr(sorted(each.items(), key=str)))} for each in suggestions],
                "can_decide": is_editor()}

    @app.route("/page_suggestions/<table>", methods=["GET"])
    def page_suggestions(table):
        def get():
            sign_in(True)
            check_table(table)
            return for_client(read_suggestions(table))
        return answer(get)

    @app.route("/page_suggestions/<table>", methods=["POST"])
    def add_page_suggestion(table):
        """ {"page": "record", "suggestion": "Markdown"} """
        def post():
            sign_in(True)
            check_table(table)
            body = body_of()
            page, text = page_of(body), text_of(body, "suggestion", required=True)
            with _save_lock:
                all_of_them = read_suggestions(table)
                next_id = max([int(each.get("id") or 0) for each in all_of_them if str(each.get("id") or 0).isdigit()], default=0) + 1
                all_of_them.append({"id": next_id, "page": page, "suggestion": text, "created_by": Security.current_user_name(),
                                    "created_on": date.today().isoformat(), "status": "Open"})
                write_suggestions(table, all_of_them)
            return for_client(all_of_them)
        return answer(post)

    @app.route("/page_suggestions/<table>/<int:suggestion_id>", methods=["PATCH"])
    def decide_page_suggestion(table, suggestion_id):
        """ {"status": "Accepted", "response": "Markdown", "version": as read} """
        def patch():
            check_editor()
            check_table(table)
            body = body_of()
            status, response = body.get("status"), text_of(body, "response")
            if status not in STATUSES:
                raise Refused(f"status must be one of {', '.join(STATUSES)}")
            with _save_lock:
                all_of_them = read_suggestions(table)
                each = next((each for each in all_of_them if str(each.get("id")) == str(suggestion_id)), None)
                if each is None:
                    raise Refused(f"There is no suggestion {suggestion_id}", 404)
                if body.get("version") != _version(repr(sorted(each.items(), key=str))):
                    raise Refused("Someone else changed this suggestion. Close the panel, open it, and try again", 409)
                decided = status != each.get("status") and not (status == "Done" and each.get("decided_by"))   # a reply, or Mark done, is not a new decision
                each.update(status=status, response=response)
                if not response:
                    each.pop("response")
                if status == "Open":
                    each.pop("decided_by", None), each.pop("decided_on", None)
                elif decided:
                    each.update(decided_by=Security.current_user_name(), decided_on=date.today().isoformat())
                write_suggestions(table, all_of_them)
            return for_client(all_of_them)
        return answer(patch)

    app_logger.info("Admin App: help and suggestions can be edited (APILOGICPROJECT_ADMIN_EDIT)")
