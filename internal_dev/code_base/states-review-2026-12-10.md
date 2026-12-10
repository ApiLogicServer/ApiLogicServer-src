# Review brief: states moved by actions (Rule.state), Dec 2026

**For:** reviewers of the states work across LogicBank, GenAI-Logic, SRA and Docs.
**Status:** working end to end on one sample; uncommitted; not yet through a BLT or a blind rebuild.

&nbsp;

## What it is

Many documents are edited for a while, then an **action** makes them count: submit, approve, ship.
This work makes that a first-class pattern:

- **LogicBank `Rule.state`** (1.35.0): one rule per state column. The moves are rows of a transition
  table (from, action, to, condition), so they are data, not code.
- **Action buttons** in the Admin App (SRA 0.2.0), each calling an API operation on the row.
- **Context engineering** that teaches the AI to recognize states in a prompt and build them this way.
- **A reference sample**, `samples/data_modeling/basic_demo_states`, with a Docs page.

&nbsp;

## Try it first (10 minutes)

1. Read the Docs page: `Docs/docs/Sample-Basic-States.md` (prompt, transition rows, `Rule.state`, diagrams).
2. Open the sample: `prototypes/manager/samples/data_modeling/basic_demo_states`. Start with
   `logic/logic_discovery/order_to_cash/order_fulfillment.py` (95 lines; the same build hand-coded it in about 250).
3. Run it (Keycloak; user `u2` is a manager, `s1` is not), open Order 17 (in Discount Review) and press the buttons.
   Clear the browser's site storage first (see `sra-test-plan.md`: the stale-config trap).

&nbsp;

## What changed, and what to look at

**LogicBank** (released as 1.34.12, 1.34.13, 1.35.0)

| Change | Look at | Why it matters |
|---|---|---|
| `Rule.state` | `logic_bank/extensions/state.py`; tests `examples/state_transitions` (9) | The new rule type. Most of the review effort belongs here |
| Condition lambdas may take `(row, logic_row)` | `rule_type/abstractrule.py`, `constraint.py`, `row_event.py`; `examples/condition_logic_row` | One-line locks and from-to checks instead of `calling=` functions |
| Quoted `server_default` fix (issue #41) | `exec_row_logic/logic_row.py` (`unquote_sql_literal`); `examples/server_default_quoted` | Text defaults arrived as `'Started'`, quotes included |

How `Rule.state` works, in brief:

- **The action is a transient attribute** (`fulfillment_action`), installed by the rule. Its setter calls
  `flag_modified` on the state column, so an action alone is an UPDATE and the rules run.
- **Routing:** several rows for one (from, action) are tried conditioned-first. A condition is a name; the rule's
  `conditions=` maps it to a lambda. A condition chooses a route; it never moves the state by itself.
- **Enforced on every path:** a new row starts in the initial state; an action needs a transition; setting the state
  directly needs a transition with no action.
- **Cleanup:** the action is cleared after flush, and on rollback (a rejected action must not repeat on the next commit).
- **Re-routing:** while an action is pending, the rule routes again each time the row's logic runs in that flush,
  so Items added in the same transaction as Submit are counted.

**GenAI-Logic (ApiLogicServer-src)**

| Change | Look at |
|---|---|
| CE: states section rewritten around `Rule.state` | `prototypes/base/docs/training/logic_bank_api.md` 1.0.37, "Work in Progress, then Actions" |
| Traceability report draws a state diagram per state column | `prototypes/base/test/api_logic_server_behave/requirements_traceability_report.py` 2.25 |
| `admin.yaml` is replaced on rebuild when the user has not edited it (content hash, not timestamps) | `create_from_model/ui_admin_creator.py` |
| Modernization: action procedures map to `Rule.state` | `prototypes/manager/system/modernization/extraction.md` 1.7 |
| LogicBank pin `>=1.35.00` | `requirements.txt`, `pyproject.toml`, `requirements-no-cli.txt` |
| Sample, prompt | `samples/data_modeling/basic_demo_states`, `samples/prompts/basic_demo_states.prompt` |
| Smaller: process level in the logic-folder stubs; `basic_demo_eai` logic uses rule names and the two-argument lambda | `use_case.py`, `readme_logic_discovery.md`; `samples/basic_demo_eai/logic` and `eai_subscribe.md` 1.10 |
| SRA build, test and ship procedure | `dev-architecture.md` 2.50, `sra-test-plan.md`, `internal_dev/code_base/sra-assessment-2026-12-09.md` |

**SRA (safrs-react-admin) 0.2.0**

- `src/components/DynInstance.tsx`: action buttons on the record page, from `admin.yaml` `actions:`
  (name, label, quoted `show_when`). About 60 lines.
- `src/rav4-jsonapi-client/authClient.ts`: Keycloak errors now keep the server's message.
- The build is in gold's `safrs-react-admin-npm-build/` (gitignored); the nw tour passed on it (`sra-test-plan.md`).

**Docs:** `Sample-Basic-States.md` (new), its screenshots in `images/transitions/`, the `Manager-readme.md` mapping and the nav entry.

&nbsp;

## Design decisions to push back on

1. **Actions, not states, are what the user sends.** The rules choose the next state. Is "set the status, commit"
   still needed anywhere (data loads, admin fixes)? Today that needs a transition row with no action.
2. **Transitions are data, conditions are code.** The business can add or remove routes, but not change what
   `green` means. Right split?
3. **The lock ("no edits once Submitted") is not part of `Rule.state`.** It is a one-line constraint. Should the rule
   take a `locked_in=` list instead?
4. **One action attribute per state column** (`fulfillment_action`, `payment_action`), not one shared `action`.
   Avoids name collisions; costs one more name per state.
5. **Entry events can fire for a route that is later re-routed** in the same flush. Side effects (messages) belong in
   after-flush events, which see the final state. Acceptable, or should the rule defer entry events?
6. **Buttons are `@jsonapi_rpc` methods** added to the model in `customize_models.py`. Simple, discoverable in
   Swagger and MCP; but each action is code the build must write.
7. **SRA's `show_when` uses `eval`** on strings from `admin.yaml`. Fine for developer-owned files; fragile (YAML quoting).

&nbsp;

## Known gaps

- **A rejected action returns HTTP 500**, not 4xx (the message is right). GenAI-Logic's `@jsonapi_rpc` error handling.
- **`Order.fulfillment_status` has no foreign key** to its state table (SQLite needs a table recreate).
- **No Behave tests** for the states. Behavior was checked by API scripts only.
- **Not yet verified:** a blind rebuild from the prompt with the new CE (after the next BLT); opt-locking on a bare
  `POST .../submit`; the report's id-to-name lookup on a project with numeric state ids.
- **The sample's data includes test Orders** (6-17). Order 17 is the Docs screenshot.
- **The prompt still counts Cancelled Orders in the balance** (a real gap the first blind build found).
- **SRA, older issues:** the stale-config trap, "Invalid Date" on empty dates, the parent total not refreshing after
  adding a child.
