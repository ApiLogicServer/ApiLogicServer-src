# Modernization samples

Recover the business requirements from existing code with AI, then rebuild them as declarative GenAI-Logic rules.

**Start here: hello world, modernization.**  `demo_eai/create_script_from_legacy.txt` is the whole process on one
screen: recover the requirements from a small legacy system, rebuild them as rules, test, report.  Paste it into the AI
in the Manager.  Clone it for your own system.

## Recipes

Each recipe is a script you paste into the AI in the Manager, with what it needs.

| Recipe | What it does |
|---|---|
| `demo_eai/create_script_from_legacy.txt` | Hello world: one shot, from the legacy code (`projects/demo_eai_legacy`) to a tested, rules-based system |
| `demo_eai/create_script.txt` | The rebuild only, from requirements already recovered (`demo_eai/demo_eai/`) |
| `erpnext/create_script.txt` | Credit control from ERPNext, an open-source business application: see `erpnext/README.md` |
| `erp/sequence.txt` | A large system, by process: the commands for three processes of an open-source ERP, each recovered and added to one project.  For reading: the legacy system is not included.  `erp/README.md` explains the generated scripts beside it |

For the method behind the large-system recipe, see the
[Modernization Overview](https://apilogicserver.github.io/Docs/Modernization-Overview/), "Large systems: by process".

## Projects

What the recipes start from and produce, in `projects/`:

| Project | What it is |
|---|---|
| `demo_eai_legacy` | The EAI demo with its docs removed, as a legacy starting point. `requirements_from_antigravity.md` and `requirements_from_claude.md` are the requirements two AIs recovered from its code without GenAI-Logic's guidance |
| `demo_eai_modernized` | The legacy system rebuilt as declarative rules, from the recovered requirements. 35 of 35 scenarios pass, with live Kafka. `transcript.md` is the run; `docs/requirements/demo_eai/ad-libs.md` lists the decisions left for review |
| `demo_eai_native` | The same EAI demo built by AI without GenAI-Logic (see `samples/requirements/demo_eai`): the comparison for `demo_eai_modernized` |
| `erpnext_credit_modernized` | ERPNext's credit control, rebuilt as rules |

`demo_eai_native` and `demo_eai_modernized` are an A/B pair on the same system: native AI against GenAI-Logic.

For the idea, the steps and what these experiments do and do not show, see the
[Modernization Overview](https://apilogicserver.github.io/Docs/Modernization-Overview/).
