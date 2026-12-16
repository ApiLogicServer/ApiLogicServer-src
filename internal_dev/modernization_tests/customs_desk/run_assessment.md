# Assessment of the last run (customs_desk/, Dec 15 2026)

**Verdict: a good build, with one real mistake.** It passes all 50 test scenarios and the score's 22 checks. The
logic is 84% declarative: 26 rules and 5 events, with no service code. The mistake is in the copy, and the
guidance that caused it has been fixed since.

## What it got right

- **Status changes are data.** The legacy Java transition map became 20 rows in a transition table, applied by one
  `Rule.state` (`declaration_status.py`). Buttons, authority responses and the timeout all request an action the
  same way.
- **A response that does not apply is kept, not rejected** (`authority_response.py`). An early, late or duplicate
  response is recorded with the reason, and the declaration is unchanged. Rejecting it would lose the message.
- **Submit reports every problem at once** (`submit.py`), as the legacy validator did, but as rules: required fields
  per agency (`Rule.required`), counts of importer and vendor parties, and the value tolerance (from settings, not a
  literal). A missing line field names the line.
- **The activity history is one rule** (`copy_row`), with the before and after status. The user and the time are
  rules on the activity table, so every writer of an activity row gets them.
- **Save keeps a stored value when the field is left blank**, and **a submitted declaration is locked**: one rule
  each, plus one lock per child table.
- **The relationships were used.** The legacy database has no foreign keys; the build used the 6 the package added,
  so totals, counts and copies are rules rather than queries.
- **The judgment calls are listed** in `docs/requirements/declaration_lifecycle/ad-libs.md`. The 🔴 items
  are the right ones to review, among them: the action names are invented, users can no longer clear the blank-kept
  fields, and what counts as an activity.

## What it got wrong, or could do better

| Where | What | Status |
|---|---|---|
| `copy_and_timeout.py` | The copy reads the original with a query (`session.get`) instead of the relationship, saying "the relationship is not loaded on a new row". That is not true: the relationship works (checked by running the copy tests with it). The AI over-applied a warning in the guidance that is about a different case. | Guidance fixed since this run |
| `save_the_form.py`, `cancel.py` | Two lists of statuses in code (which statuses can be edited, which mean "sent") repeat what the transition table knows. Minor. | Open: a design choice |
| `submit.py` | Each line's required fields are checked on the line, so Submit re-checks every line. That costs more than a count on the declaration, but it names the line in the message. A fair choice. | No change |

## What happened during the run

- **The sample data changed.** The step that checks the message feed sent a live sample response, which released one
  sample declaration (status SUBM to RELS). The build left it, as its guidance says. Harmless, but the seed data is
  no longer exactly as shipped.
- **One test step was reworded** (a step with an empty argument did not match), then the tests passed.
- **It ran against a live Kafka broker,** so the messages were real, not simulated.

## Code size, legacy and new

Counted without blank lines, comments, docstrings or imports. Tests, data model and UI are left out of the logic rows.

| | Legacy (Java, XML, SQL) | GenAI-Logic (Python) |
|---|---|---|
| **Business logic** (action classes, rule-set XML, validator, transition map, required-field SQL) | 295 lines, 14,300 characters | 109 lines, 9,300 characters (26 rules, 5 events) |
| **Integration and timer** | 53 lines, 2,500 characters (the message send is a stub) | 5,200 characters: a live Kafka consumer, two message mappers, the timeout scan |
| **Loading, saving and plumbing** | 58 lines | 0: the API is generated |
| **Data model** | 112 lines (JPA entities) | 0: the models are generated |

**How to read it:**

- **The logic is smaller, but not dramatically:** about 2.7 times by lines, and only about 1.5 times by characters,
  because a rule is one long line.
- **The legacy is not a fair sample of real code.** It was written by the same AI, deliberately short: no getters and
  setters, logging or error handling. Real legacy code is usually longer per rule, so this probably understates the
  difference, but this test cannot show by how much.
- **The new side does more** than the legacy did: real message handling where the legacy had a stub, plus a generated
  API, admin app and optimistic locking at no code cost.
- **The size that matters is on a real system.** This test checks that the right patterns are built; it is too small
  and too clean to measure the ratio.

## How it compares with the earlier build

The earlier build (`customs_desk_20261215-2041/`) needed hand edits to reach the same shape: a hand-written query of
the transition table, and the user and time set in each event. This build did both correctly on its own, from the
guidance written during that review. That is the point of the test: a guidance change is checked by a blind build,
not by hand.
