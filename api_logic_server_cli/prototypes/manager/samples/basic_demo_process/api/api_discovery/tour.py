"""
The guided tour (Dec 2026), http://localhost:5656/tour

One page shows three things at once: the live Admin App, a diagram (the workflow, with where the Order is now; or the
database, with live values), and the guide. The page is ui/tour/index.html; it runs in the browser and uses only the
Admin App, the API, and (for the missed deadline) the timer debug service.

/tour/source gives the page the project's own prompt and rules, so what it shows is what runs.
"""
import logging
import re
from pathlib import Path
from flask import jsonify, send_from_directory

app_logger = logging.getLogger(__name__)

LOGIC = "logic/logic_discovery/order_to_cash"
SOURCE = {
    "requirements": "docs/requirements/basic_demo_process/requirements_as_given.md",
    "check_credit": f"{LOGIC}/place_order/check_credit.py",
    "order_approval": f"{LOGIC}/order_approval.py",
    "order_fulfillment": f"{LOGIC}/order_fulfillment.py",
}
""" the only files /tour/source returns """


def _script(project_dir: Path) -> str:
    """ the build instructions in the creation prompt: its text block, less the // notes and blank lines """
    text = (project_dir / "docs/requirements/project_creation_prompt.md").read_text(encoding="utf-8")
    block = re.search(r"```text\n(.*?)```", text, re.S)
    lines = block.group(1).splitlines() if block else []
    return "\n".join(line for line in lines if line.strip() and not line.startswith("//"))


def add_service(app, api, project_dir, swagger_host: str, PORT: str, method_decorators=[]):
    project_dir = Path(project_dir).resolve()

    @app.route('/tour', methods=['GET'])
    def tour():
        """ the guided tour page """
        return send_from_directory(project_dir / "ui" / "tour", "index.html")

    @app.route('/tour/source', methods=['GET'])
    def tour_source():
        """ the project's prompt and rules, for the tour to show """
        source = {name: (project_dir / path).read_text(encoding="utf-8") for name, path in SOURCE.items()}
        return jsonify(script=_script(project_dir), **source)

    app_logger.debug("..tour: /tour (guided tour)")
