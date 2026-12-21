# Generators

These scripts generate this project's governance documents from its models, rules and requirements. Run them from the project root; they find the project from their own location, so they work in a Manager, in a nested sample, or on their own.

| Generator | Writes | Run |
|---|---|---|
| `logic_diagram_gv.py` | Logic diagrams, per requirement: `docs/requirements/<requirement>/logic_diagrams/` (needs Graphviz) | `python docs/generators/logic_diagram_gv.py --each` |
| `ontology_gv.py` | The ontology (OWL), SHACL shapes, column lineage and a readable page: `docs/ontology/` | `python docs/generators/ontology_gv.py` |
| Requirements Traceability Report | `docs/requirements/Requirements Traceability Report.md` | `cd test/api_logic_server_behave && python requirements_traceability_report.py run` |

The Requirements Traceability Report generator lives with the tests, in `test/api_logic_server_behave/`, because it reads the test run's logs.

Or ask your AI assistant: *create logic diagram for each requirement*, *create the ontology*, *run the requirements traceability report*.
