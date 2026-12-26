"""
The guided tour (Dec 2026), http://localhost:5656/tour

One page shows three things at once: the live Admin App, a diagram (the workflow, with where the Order is now; or the
database, with live values), and the guide. The page is ui/tour/index.html; it runs in the browser and uses only the
Admin App, the API, and (for the missed deadline) the timer debug service.

The server's own address, http://localhost:5656, opens a start page (ui/tour/start.html): take the tour, or open the
Admin App. The Admin App's address, /admin-app/index.html, still goes straight there.

/tour/source gives the page the project's own prompt and rules, so what it shows is what runs.
"""
import logging
import re
from pathlib import Path
from flask import jsonify, request, send_from_directory

app_logger = logging.getLogger(__name__)

LOGIC = "logic/logic_discovery/order_to_cash"
SOURCE = {
    "check_credit": f"{LOGIC}/place_order/check_credit.py",
    "order_approval": f"{LOGIC}/order_approval.py",
    "order_fulfillment": f"{LOGIC}/order_fulfillment.py",
}
""" the only files /tour/source returns """


def _prompt(project_dir: Path) -> str:
    """ the prompt that creates this project: the text block of project_creation_prompt.md """
    text = (project_dir / "docs/requirements/project_creation_prompt.md").read_text(encoding="utf-8")
    block = re.search(r"```text\n(.*?)\n```\s*$", text, re.S)
    return block.group(1) if block else ""


def add_service(app, api, project_dir, swagger_host: str, PORT: str, method_decorators=[]):
    project_dir = Path(project_dir).resolve()

    @app.before_request
    def start_page():
        """ / is the start page, instead of the redirect to the Admin App in ui/admin/admin_loader.py """
        if request.path == '/' and request.method == 'GET':
            return send_from_directory(project_dir / "ui" / "tour", "start.html")

    @app.route('/tour', methods=['GET'])
    def tour():
        """ the guided tour page """
        return send_from_directory(project_dir / "ui" / "tour", "index.html")

    @app.route('/tour/source', methods=['GET'])
    def tour_source():
        """ the project's prompt and rules, for the tour to show """
        source = {name: (project_dir / path).read_text(encoding="utf-8") for name, path in SOURCE.items()}
        return jsonify(prompt=_prompt(project_dir), **source)

    app_logger.debug("..tour: /tour (guided tour)")
