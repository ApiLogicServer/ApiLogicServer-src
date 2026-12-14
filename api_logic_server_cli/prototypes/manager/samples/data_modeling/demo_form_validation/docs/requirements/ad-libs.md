## Ad-Libs Report
**2 items need your review. 4 FYIs: standard patterns, no action needed.**

| Where | Item | Action |
|---|---|---|
| `declaration/save_the_form.py` | 🔴 With keep_old_if_empty, a user cannot clear entry location, remarks or declared value from the form: a blank keeps the stored value. That is what the requirement asks; confirm it is wanted. | To allow clearing, remove the column from the rule. |
| `declaration/submit.py` | 🔴 "Every Party needs a name, city and country" is checked on every save of a Party, not only on Submit. A Party cannot be saved half-entered. | To check only on Submit, add `when=` reading the Declaration's status. |
| `declaration/submit.py` | 🟡 The Submit checks are collected (Rule.required collects by default; the line-count and email constraints say `collect=True`), so one response lists every error (requirement 4). | None |
| `declaration/audit.py` | 🟡 The audit is an event (the old values are needed); the one-rule form, `RuleExtension.copy_row`, copies current values only. | None |
| `declaration/copy_a_declaration.py` | 🟡 Copy is an event on insert when copied_from_id is set; `copy_children` copies Lines and Parties, and their rules recompute the totals. The header is not copied: the copy starts as a new Draft. | None |
| schema | 🟡 New database: declaration, declaration_line, party, declaration_audit; copied_from_id is a self-reference to the source declaration. | None |

### Patterns recognized

| Requirement | Phrase that matched | Pattern → construct | |
|---|---|---|---|
| Save the Form 1 | "a blank entry location or remarks keeps the stored value" | Keep old if empty → `RuleExtension.keep_old_if_empty` | 🟡 clear |
| Submit 1, 2 | "can be Submitted only with", "needs a name, city and country" | Required fields → `Rule.required` (`when=`, `any_of=`) | 🟡 clear |
| Submit 4 | "Show the user every error at once" | Collect all failures → `collect=True` | 🟡 clear |
| Audit 1 | "record an audit row with the old and new values" | Audit → commit event, `new_logic_row` | 🟡 clear |
| Copy a Declaration 1 | "created as a copy of another: its Lines and Parties are copied" | Clone → `copy_children` | 🟡 clear |

### Why not rules

| Requirement | What was built | Rule considered | Why it cannot express it |
|---|---|---|---|
| Audit 1 | commit event | `RuleExtension.copy_row` | the audit row needs the old values; copy_row copies current values only |
| Copy a Declaration 1 | row event with `copy_children` | none | copying a row's children is an action, not a derivation |

### Walkthrough

1. **Basic data model:** four tables from the Data section; money is NUMERIC(15,2).
2. **Run impl-req:** five use cases in `logic/logic_discovery/declaration/`: 11 rules, 2 events.
3. **Testing:** 12 scenarios, all passing; Requirements Traceability Report ✅.
4. **Assistant and model:** Claude Code, claude-opus-5-5.
