# Data modeling samples

How to shape the data so that rules can govern it.

| Project | Pattern |
|---|---|
| `demo_emp_types` | Entity subtypes: single-table inheritance with a type column, and two independent classifications (employment type and military status) on one entity |
| `basic_demo_sales_by_month` | `insert_parent`: rollup (bucket) rows keyed by a composite natural key, created automatically on first use |
| `basic_demo_states` | States moved by actions: state and transition tables, `Rule.state` (routing, checks, two states on one row), action buttons in the Admin App |
| `demo_form_validation` | Legacy form validation: a blank keeps the stored value (`keep_old_if_empty`), required fields with conditions (`Rule.required`), every error reported at once (`collect=True`); audit and copy with the `LogicRow` helpers (`are_attributes_changed`, `set_same_named_attributes`, `copy_children`). Requirements: `samples/prompts/demo_form_validation.prompt` |
