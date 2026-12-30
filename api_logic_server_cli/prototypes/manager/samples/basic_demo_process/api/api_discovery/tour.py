"""
The Live Demo (Dec 2026), http://localhost:5656/tour

One page shows three things at once: the live Admin App, a diagram (the workflow, with where the Order is now; or the
database, with live values), and the guide. It is short: the key ideas, one per page. The detail is in
docs/requirements/order_to_cash/walkthrough.md. The page is ui/tour/index.html; it runs in the browser and uses only the
Admin App and the API.

The server's own address, http://localhost:5656, opens a start page (ui/tour/start.html): run the demo, or open the
Admin App. The Admin App's address, /admin/admin, still goes straight there.

/tour/source gives the page the project's own prompt and rules, so what it shows is what runs (and whether Kafka is
configured, so the demo can say if the message was sent or only logged).
"""
import logging
import re
from datetime import datetime
from pathlib import Path
from flask import jsonify, request, send_from_directory
from integration.kafka import kafka_producer

app_logger = logging.getLogger(__name__)

LOGIC = "logic/logic_discovery/order_to_cash"
SOURCE = {
    "check_credit": f"{LOGIC}/place_order/check_credit.py",
    "app_integration": f"{LOGIC}/app_integration.py",
}
STEPS = ["Welcome", "Step 1", "Step 1, the rules", "Step 2", "Step 2, trust", "Step 3", "Step 4", "The end"]
CODE = "logic/procedural/credit_service.py"
""" the only files /tour/source returns (and the prompt) """


def _report(project_dir: Path, feature: str = "Check Credit") -> dict:
    """ one requirement from the Requirements Traceability Report, for the last page: its text and its rules (Requirements in detail),
    and the tests that ran """
    path = project_dir / "docs/requirements/Requirements Traceability Report.md"
    if not path.exists():
        return {"requirement": "", "rules": [], "tests": []}
    text = path.read_text(encoding="utf-8")
    part = re.search(rf"^#### {feature}\s*$(.*?)^####? ", text, re.S | re.M)
    block = re.search(r"^```\n(.*?)\n```", part.group(1) if part else "", re.S | re.M)
    requirement = block.group(1).strip() if block else ""
    rules = [{"rule": rule, "says": says} for rule, says in re.findall(r"^\| `(.+?)` \| [^|]* \| [^|]* \| (.*?) \| ", part.group(1) if part else "", re.M)]
    tests = []
    part = re.search(rf"^### Feature: {feature}\s*$(.*?)(?=^### Feature: |\Z)", text, re.S | re.M)
    for scenario in re.split(r"^#### Scenario: ", part.group(1) if part else "", flags=re.M)[1:]:
        title = scenario.splitlines()[0]
        steps = re.findall(r"^(?:&emsp;)+\s*((?:Given|When|Then|And|But) .*?)\s*$", scenario, re.M)
        tests.append({"name": re.split(r" [\u2705\u274c]", title)[0].strip(), "passed": "\u2705" in title, "steps": steps})
    return {"requirement": requirement, "rules": rules, "tests": tests}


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

    @app.route('/tour/agent-change.jpg', methods=['GET'])
    def tour_agent():
        """ step 3's picture: a real business change, made in the Agent window """
        return send_from_directory(project_dir / "ui" / "tour", "agent-change.jpg")

    @app.route('/tour/source', methods=['GET'])
    def tour_source():
        """ the project's prompt and rules, for the demo to show """
        source = {name: (project_dir / path).read_text(encoding="utf-8") for name, path in SOURCE.items()}
        code = (project_dir / CODE).read_text(encoding="utf-8")
        code = re.sub(r'^""".*?^"""\n', '', code, count=1, flags=re.S | re.M)      # as AI wrote it: without the notes we added at the top
        return jsonify(prompt=_prompt(project_dir), code=code, report=_report(project_dir), kafka=kafka_producer.producer is not None, **source)

    @app.route('/tour/now', methods=['POST'])
    def tour_now():
        """ where the person is in the demo, for their AI partner: written to logs/demo_now.md, which demo_debrief.md tells it to
        read. Only a step number, a yes/no and an Order number are taken from the page, so no text can be passed to the AI. """
        now = request.get_json(silent=True) or {}
        try:
            step, order, done = int(now.get('step')), int(now.get('order') or 0), now.get('done') is True
        except (TypeError, ValueError):
            return jsonify(error="step and order are numbers"), 400
        if not 0 <= step < len(STEPS) or order < 0:
            return jsonify(error="no such step"), 400
        name = STEPS[step]
        (project_dir / "logs").mkdir(exist_ok=True)
        (project_dir / "logs" / "demo_now.md").write_text(
            f"# Where the person is in the Live Demo\n\n- **At:** {name}\n- **Pressed its button yet:** {'yes' if done else 'no'}\n"
            f"- **Their Order:** {order or 'none yet'}\n- **As of:** {datetime.now():%Y-%m-%d %H:%M:%S}\n\n"
            "What to ask them: the row for this step in demo_debrief.md\n", encoding="utf-8")
        return jsonify(ok=True)

    app_logger.debug("..tour: /tour (Live Demo)")
