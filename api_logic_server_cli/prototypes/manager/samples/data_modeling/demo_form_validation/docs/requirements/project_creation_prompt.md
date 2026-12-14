Copied verbatim from samples/prompts/demo_form_validation.prompt:

```text
// Executable Requirements - demo_form_validation:
//   a declaration form, as legacy form systems build them: blanks keep stored values,
//   required fields (some conditional), every error reported at once on Submit,
//   an audit trail, and copying a declaration with its lines and parties.

// Paste this entire text into your Coding Assistant
// Or, paste just this:
//   Create demo_form_validation from samples/prompts/demo_form_validation.prompt

// What to expect: rules, not a validation service.
//   Save the Form:        RuleExtension.keep_old_if_empty
//   Submit:               Rule.required (with when=, any_of=), constraints with collect=True
//   Audit:                RuleExtension.copy_row, with logic_row.are_attributes_changed
//   Copy a Declaration:   logic_row.copy_children, in an event
// The built project is samples/data_modeling/demo_form_validation.

Create demo_form_validation as a new database.

Process: Declaration

Data
    A Declaration has an entry location, remarks, a declared value, a status
    (Draft or Submitted), and Lines and Parties.
    A Line has a description, a quantity and a unit price.
    A Party has a role (Importer or Vendor), a name, city, country, state,
    postal code, fax and email.

Save the Form
    1. The form saves every field, blanks included. When a Declaration is saved,
       a blank entry location or remarks keeps the stored value,
       and so does a declared value of zero.

Totals
    1. The Line amount is the quantity * unit price.
    2. The Declaration's amount total is the sum of its Line amounts,
       and its line count is the count of its Lines.

Submit
    1. A Declaration can be Submitted only with an entry location
       and a declared value, and at least one Line.
    2. Every Party needs a name, city and country;
       a state and postal code when the country is US or CA;
       and an Importer needs a fax or an email.
    3. An email, if entered, must contain @.
    4. Show the user every error at once, not one at a time.

Audit
    1. When a Declaration's status or declared value changes,
       record an audit row with the old and new values, and when.

Copy a Declaration
    1. A Declaration can be created as a copy of another:
       its Lines and Parties are copied, and it starts as a Draft.
```
