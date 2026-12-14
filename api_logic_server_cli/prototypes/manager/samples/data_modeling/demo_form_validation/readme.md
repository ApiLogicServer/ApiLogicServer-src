---
title: Sample_Form_Validation
do_process_code_block_titles: True
version: 1.01 (12/14/2026) - TL;DR screenshot: the requirements beside Submit's error message
         1.00 (12/14/2026) - first version
source: docs/Sample-Form-Validation
Propagation: see api_logic_server_cli/sample_mgr/create_readme.py
---


<blockquote>

**TL;DR - Form Validation, as Rules**


<div style="float: right; width: 400px; margin: 0 0 0.5em 1.5em;" markdown>

[![The requirements, and the running system: Submit reports every error at once](https://raw.githubusercontent.com/ApiLogicServer/Docs/main/docs/images/form_validation/submit-every-error.jpg)](https://raw.githubusercontent.com/ApiLogicServer/Docs/main/docs/images/form_validation/submit-every-error.jpg)

<small>Left, the requirements. Right, Submit on an empty Declaration: one message lists every problem (Submit 1 and 4). Click to enlarge.</small>

</div>

**What it is:** a Declaration form with Lines and Parties, built the way legacy form systems work: a field left blank keeps its stored value, required fields (some only under a condition) are checked on Submit, every error is reported at once, changes are audited, and a Declaration can be copied with its Lines and Parties.

**How it's created:** you paste one line into your AI assistant: `Create demo_form_validation from samples/prompts/demo_form_validation.prompt`. The delivered project is `samples/data_modeling/demo_form_validation`.

**What to learn from it** - the patterns every legacy form system has, as one-line rules instead of a validation service:

* **Keep if blank:** `RuleExtension.keep_old_if_empty`
* **Required fields:** `Rule.required`, with `when=` for conditions and `any_of=` for "at least one of"
* **Show all errors:** `collect=True`, so the user sees every problem, not just the first
* **Audit and copy:** the `LogicRow` helpers (`are_attributes_changed`, `set_same_named_attributes`, `copy_children`)


</blockquote>

# Form Validation

## Overview

Legacy form code is mostly loops: for each field, if the new value is blank keep the old one; for each required field, if it is empty add a message; at the end, if there are messages, raise them all. Written literally, an AI ports those loops into a validation service. Named as patterns, each is one rule.

&nbsp;

## The requirements

The prompt is short. An excerpt (the full text is `samples/prompts/demo_form_validation.prompt`):

```text
Save the Form
    1. The form saves every field, blanks included. When a Declaration is saved,
       a blank entry location or remarks keeps the stored value,
       and so does a declared value of zero.

Submit
    1. A Declaration can be Submitted only with an entry location
       and a declared value, and at least one Line.
    2. Every Party needs a name, city and country;
       a state and postal code when the country is US or CA;
       and an Importer needs a fax or an email.
    3. An email, if entered, must contain @.
    4. Show the user every error at once, not one at a time.
```

&nbsp;

## The rules

Submit is six rules (the email check, not shown, is the sixth), each traced to its requirement. A failed Submit returns every message together:

**logic/logic_discovery/declaration/submit.py:**
```python title="logic/logic_discovery/declaration/submit.py"
submitted = lambda row: row.status == 'Submitted'
Rule.required(on=Declaration, columns=[Declaration.entry_location, Declaration.declared_value],
              zero_is_empty=[Declaration.declared_value], when=submitted)
Rule.constraint(validate=Declaration, when_condition=submitted,
                as_condition=lambda row: row.line_count > 0,
                error_msg="Declaration {row.id}: at least one Line is required to Submit", collect=True)
Rule.required(on=Party, columns=[Party.name, Party.city, Party.country])
Rule.required(on=Party, columns=[Party.state, Party.postal_code],
              when=lambda row: row.country in ('US', 'CA'))
Rule.required(on=Party, any_of=[Party.fax, Party.email], when=lambda row: row.role == 'Importer')
```

Save the Form is one rule. Because it runs first (an early event), the other rules see the restored values:

**logic/logic_discovery/declaration/save_the_form.py:**
```python title="logic/logic_discovery/declaration/save_the_form.py"
RuleExtension.keep_old_if_empty(on=Declaration,
                                columns=[Declaration.entry_location, Declaration.remarks],
                                zero_is_empty=[Declaration.declared_value])
```

Audit and Copy are short events using the `LogicRow` helpers. The same helpers are in the `nw` sample (`employee_audit.py`, `clone_order.py`), but this sample is the easier place to read them:

| Use case | Helpers |
|---|---|
| Audit | `are_attributes_changed`, `new_logic_row`, `link`, `set_same_named_attributes`, `insert`; for a plain audit row, one `RuleExtension.copy_row` |
| Copy a Declaration | `copy_children`: each Line and Party is copied with its like-named values, and the totals follow |

&nbsp;

## Things to notice

* **Required at a moment is not `nullable=False`.** The Declaration is saved many times before it is complete; `Rule.required` with `when=` checks it on Submit. `nullable=False` is for fields required from the first insert.
* **Keeping blanks is a decision.** With `keep_old_if_empty`, a user can no longer clear those fields. The build records it in `docs/requirements/ad-libs.md` for review.
* **`collect=True` is opt-in on `Rule.constraint`,** and the default for `Rule.required`. The failures are raised once, before commit logic and after-flush events, so nothing is published for a failed Submit.

**Try it in the Admin App:** the Declaration and Party pages have a short tour (the (?) icon): what to try on the seed data, what you will see, and which rule does it. Your AI assistant wrote it from the requirements and tests, on request ("write the admin tour").

These patterns are listed with the others in [Logic Patterns](Logic#logic-patterns-name-them-in-your-requirements). They need LogicBank 1.36.00 or later.
