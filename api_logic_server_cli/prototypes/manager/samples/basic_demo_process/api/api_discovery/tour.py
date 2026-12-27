"""
The Live Demo (Dec 2026), http://localhost:5656/tour

One page shows three things at once: the live Admin App, a diagram (the workflow, with where the Order is now; or the
database, with live values), and the guide. It is short: the key ideas, one per page. The detail is in
docs/requirements/order_to_cash/walkthrough.md. The page is ui/tour/index.html; it runs in the browser and uses only the
Admin App and the API.

The server's own address, http://localhost:5656, opens a start page (ui/tour/start.html): run the demo, or open the
Admin App. The Admin App's address, /admin-app/index.html, still goes straight there.

/tour/source gives the page the project's own prompt and rules, so what it shows is what runs (and whether Kafka is
configured, so the demo can say if the message was sent or only logged).
"""
import logging
import re
from pathlib import Path
from flask import jsonify, request, send_from_directory
from integration.kafka import kafka_producer

app_logger = logging.getLogger(__name__)

LOGIC = "logic/logic_discovery/order_to_cash"
SOURCE = {
    "check_credit": f"{LOGIC}/place_order/check_credit.py",
    "app_integration": f"{LOGIC}/app_integration.py",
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
        """ the Live Demo page """
        return send_from_directory(project_dir / "ui" / "tour", "index.html")

    @app.route('/tour/source', methods=['GET'])
    def tour_source():
        """ the project's prompt and rules, for the demo to show """
        source = {name: (project_dir / path).read_text(encoding="utf-8") for name, path in SOURCE.items()}
        return jsonify(prompt=_prompt(project_dir), kafka=kafka_producer.producer is not None, **source)

    app_logger.debug("..tour: /tour (Live Demo)")
