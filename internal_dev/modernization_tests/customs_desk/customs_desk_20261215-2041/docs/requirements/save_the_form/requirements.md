# Save the Form

Verbatim excerpt of docs/requirements/declaration_lifecycle/requirements.md (process declaration_lifecycle).
Logic: logic/logic_discovery/declaration_lifecycle/save_the_form.py

## 2. Save the Form

Feature: Save the Form

**R1. Editable only while with the broker.** A declaration, its lines and its parties can be changed only in status DRFT,
REJD or TMOT; otherwise the save fails with "cannot be changed in status ...".
*Source:* `action/CheckEditable.java` line 10; `util/DeclStatus.java` line 22

**R2. A blank field keeps the stored value.** On save, a blank entry port, agency or remarks keeps the stored value; a
declared value of 0 also counts as blank.
*Source:* `action/MergeHeaderPreserveExisting.java` lines 15-19

**R3. Lines and parties are the grid.** Saving replaces the declaration's lines (numbered 1, 2, ... in order) and
parties. [simplified] In the API this is ordinary inserts, updates and deletes of the child rows.
*Source:* `action/ReplaceLinesAndParties.java` lines 10-24

**R4. Last updated.** Every save stamps the user and time.
*Source:* `action/PersistDeclaration.java` lines 10-11
