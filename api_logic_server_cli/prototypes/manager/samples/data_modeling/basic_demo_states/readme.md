---
title: Sample_Basic_States
do_process_code_block_titles: True
version: 1.05 (12/13/2026) - TL;DR follows the sample convention: What it is, How it's created, What to learn from it
         1.04 (12/12/2026) - review: value section on actions; one section for the state data; appendix without history
         1.03 (12/12/2026) - TL;DR defines states and transitions; state diagrams follow the prompt; prompt lines wrapped
         1.02 (12/10/2026) - Appendix - Work In Progress
         1.01 (12/10/2026) - the prompt verbatim, the transition rows, Rule.state, state diagrams and screenshots, from the first complete build
         1.00 (12/9/2026) - first version, written before the first complete build
source: docs/Sample-Basic-States
Propagation: see api_logic_server_cli/sample_mgr/create_readme.py
---


<blockquote>

**TL;DR - States, Transitions and Actions**


<div style="float: right; width: 330px; margin: 0 0 0.5em 1.5em;" markdown>

```mermaid
---
title: "Lifecycle: Order Fulfillment (excerpt)"
---
stateDiagram-v2
    direction LR
    state "Discount Review" as DR
    Started --> Cancelled: cancel
    Started --> DR: submit [green]
    Started --> Submitted: submit
```

</div>

**What it is:** an order-to-cash system. Each Order has two states: fulfillment (Started → Discount Review → Submitted → Shipped, or Cancelled) and payment (Unpaid → Invoiced → Paid). Users press actions (Submit, Approve Discount, Ship, Pay); one rule checks each action and computes the next state, the other rules react (discount, credit check, can't ship until paid), and shipped Orders are published to Kafka.

**How it's created:** you paste one line into your AI assistant: `Create basic_demo_states from samples/prompts/basic_demo_states.prompt`. It starts from the basic demo database, adds the state and transition tables, security (a manager approves discounts) and the rules ([Creation](#creation)).

**What to learn from it** - states, transitions and actions, as rules:

- A **state** (a node) is where a document is in its life. 
- A state has **transitions** (edges) to other states.
- Transitions are triggered by an **action** (a button), and chosen by a **condition** when an action has more than one route. 
 
For example, a *Started* Order has the actions *Cancel* and *Submit*; Submit goes to *Discount Review* if the Order has more than 10 green units, else to *Submitted*. In the diagram, `[green]` is the name of that test: a lambda, defined in code.

**The payoff:** the user says what to do (Submit), not where to go. The next state is computed and every action is checked, on every path: Admin App, API, message or AI agent. The same build hand-coded was about 250 lines of Python; with `Rule.state`, the two state files are 97 lines.

**Your requirements state them as text, or as a Mermaid diagram like this one.** The AI turns them into:

- **Tables** of the valid states and transitions: each arrow is a row, which you can edit in the Admin App, not code.
- **One rule, `Rule.state`,** that enforces them.
- **An API call and a button for each action** (`POST /api/Order/<id>/submit`). The action is named by a virtual attribute (`fulfillment_action`, not a column).

**At runtime,** pressing a button (or calling the API) saves the Order with its action set. In that one transaction, `Rule.state` changes the state, or rejects an action with no arrow from the current state, and the other rules react: Submit records `date_submitted`, Ship requires Paid, and Approve flows the discount into the Order total and the customer's balance.

<div style="clear: both;"></div>


</blockquote>

&nbsp;

## Overview

Many documents are edited for a while, then something makes them count: submit, approve, ship. This sample shows that pattern with an Order, in two independent states:

- **Fulfillment:** Started → (Discount Review) → Submitted → Shipped, or Cancelled.
- **Payment:** Unpaid → Invoiced → Paid.

Each change of state is made by an action, and checked by one rule (see [The value](#the-value-actions-are-checked-and-the-next-state-computed), below).

&nbsp;

## What it shows

| Concept | In this sample |
|---|---|
| **Checked actions** | An action not allowed in the current state is rejected, on every path |
| **States in the model** | The states and the transitions between them become tables, so they can be read, browsed and changed like any other data |
| **Actions** | Submit, Approve Discount, Reject Discount, Ship, Cancel, Invoice, Pay |
| **Computed next state** | Submit goes to Discount Review when the Order has more than 10 units of green Products, otherwise to Submitted |
| **Checks on an action** | Submit needs at least one Item; Ship needs the Order to be Paid; only a manager may approve a discount |
| **Values set by an action** | When it was submitted; who approved the discount, and when |
| **An action feeds the rules** | Approving the discount changes Item amounts, so the Order total, the customer's balance and the credit check all re-derive |
| **What holds in a state** | Once Submitted, the Order and its Items cannot be edited, except by the actions |
| **Two states on one row** | Fulfillment and payment, with checks across them (can't ship until paid) |
| **Messaging** | Shipped Orders are published to Kafka |

&nbsp;

## The requirements

This is the prompt, verbatim: [`samples/prompts/basic_demo_states.prompt`](https://github.com/ApiLogicServer/ApiLogicServer-src/blob/main/api_logic_server_cli/prototypes/manager/samples/prompts/basic_demo_states.prompt). Lines starting with `//` are notes for the reader, not requirements.

**basic_demo_states.prompt:**
```text title="basic_demo_states.prompt"
// Executable Requirements - basic_demo_states:
//   an Order transitions through states, by actions (buttons)

// Paste this entire text into your Coding Assistant
// Or, paste just this:
//   Create basic_demo_states from samples/prompts/basic_demo_states.prompt

// The requirements name the states and actions; they do not design the tables.
// Recognizing the states, and adding them to the schema,
//   is part of what this sample shows.
// The process heading groups the logic:
//   expect logic/logic_discovery/order_to_cash/, with the use cases beneath it.
// Deliberate conflict, for testing: Check Credit 4 (Item amount)
//   vs Approve Discount (green Items get 10% off).
//   Resolution, once we have seen what a build does with it:
//     Check Credit 4:   The Item amount is the quantity * unit_price,
//                       less the Item's discount percent
//     Approve Discount: ... and its green Items get a discount percent of 10.
//   The transition sets an input (discount percent);
//   the existing formula derives the amount.

Create basic_demo_states from samples/dbs/basic_demo.sqlite, and add security.

Process: Order to Cash

On Placing Orders, Check Credit
    1. The Customer's balance is less than the credit limit
    2. The Customer's balance is the sum of the unshipped, not Cancelled,
       Order amount_total
    3. The Order's amount_total is the sum of the Item amount
    4. The Item amount is the quantity * unit_price
    5. The Item unit_price is copied from the Product unit_price

Order Fulfillment: an Order transitions through fulfillment states,
by actions (buttons on the Order form)
    1. A new Order is Started.
    2. Submit: a Started Order goes to Discount Review if it has more than
       10 units of green Products, otherwise to Submitted.
       The Order must have at least one Item. Record when it was submitted.
    3. Approve Discount: a Discount Review Order goes to Submitted,
       and its green Items get a 10% discount.
       Only a manager may approve.
       Record who approved it (the user name) and when.
    4. Reject Discount: a Discount Review Order goes to Submitted,
       at full price.
       Only a manager may reject.
    5. Ship: a Submitted Order goes to Shipped, and sets date_shipped.
       It must be Paid first.
    6. Cancel: a Started, Discount Review or Submitted Order goes to Cancelled.
    7. Once Submitted, the Order and its Items cannot be changed,
       except by these actions.

Order Payment: an Order transitions through payment states,
by actions (buttons on the Order form)
    1. A new Order is Unpaid.
    2. Invoice: an Unpaid Order goes to Invoiced.
       It must be Submitted (fulfillment) first.
    3. Pay: an Invoiced Order goes to Paid.

Use case: App Integration
    1. Publish the Order to Kafka topic 'order_shipping' when it is Shipped.
```

The build turns the two state clauses into these transitions (the Requirements Traceability Report draws them from the rule and its transition rows):

```mermaid
stateDiagram-v2
    state "Started" as s0
    state "Discount Review" as s1
    state "Submitted" as s2
    state "Shipped" as s3
    state "Cancelled" as s4
    [*] --> s0
    s0 --> s1 : submit [green]
    s0 --> s2 : submit
    s1 --> s2 : approve_discount
    s1 --> s2 : reject_discount
    s2 --> s3 : ship
    s0 --> s4 : cancel
    s1 --> s4 : cancel
    s2 --> s4 : cancel
    s3 --> [*]
    s4 --> [*]
```

```mermaid
stateDiagram-v2
    state "Unpaid" as s0
    state "Invoiced" as s1
    state "Paid" as s2
    [*] --> s0
    s0 --> s1 : invoice [fulfillment_status Submitted]
    s1 --> s2 : pay
    s2 --> [*]
```

`[fulfillment_status Submitted]` is a check across the two states: Invoice is allowed only once the Order is Submitted.

The prompt has a deliberate conflict, to show that the AI does not silently guess: Check Credit says the Item amount is quantity * unit_price, and Approve Discount changes it. The build asks, or resolves it and flags it in ad-libs. Either way the resolution is the one in the `//` note: a discount percent on the Item, which the amount formula reads.

&nbsp;

## The value: actions are checked, and the next state computed

The user says **what to do** (Submit), not where to go. One rule, `Rule.state`, does the rest:

- **The action must be valid for the current state.** Ship on a Started Order is rejected, with the reason: `action ship is not allowed in fulfillment_status Started`.
- **The next state is computed.** Submit takes a Started Order to Discount Review or Submitted; the user never sets the state.
- **One action can branch.** Submit has two routes, chosen by a condition: Discount Review if the Order has more than 10 green units, else Submitted.
- **It is enforced on every path:** the Admin App, the API, a message, an AI agent. It is a rule, not button code, so there is no way around it.
- **The transitions are data.** Each arrow is a row of a table (from state, action, to state, condition): visible, and editable in the Admin App. A new route is a new row, not new code.

**A simpler form, with no actions.** If a system has no buttons, and users set the state directly, the transition rows leave the action empty, and `Rule.state` checks the change instead:

```
PATCH /api/Order/6   {"payment_status": "Paid"}
```

| from | to | condition |
|---|---|---|
| (new) | Unpaid | |
| Unpaid | Invoiced | |
| Invoiced | Paid | |

A change with no matching row is rejected: `payment_status cannot change from Unpaid to Paid`. This sample uses actions for every change, so it rejects a direct change, with a hint (`fulfillment_status cannot change from Submitted to Started (use the action ...)`).

&nbsp;

## What the build creates for a state

When a requirement describes states changed by actions ("Submit changes an Order from Started to Submitted"), the build creates the following, **per state column**. Below, `<Doc>` is the document (`Order`) and `<lifecycle>` names the lifecycle (`fulfillment`, `payment`): `<lifecycle>_status` is the state column.

| # | What | Where | In this sample (fulfillment) |
|---|---|---|---|
| 1 | **State table:** one row per state | database, `sys_<lifecycle>_state` (`name` is the key) | 5 rows: Started ... Cancelled |
| 2 | **Transition table:** one row per allowed state change: from, action, to, condition | database, `sys_<lifecycle>_transition`; from and to are foreign keys to the state table | 9 rows (below) |
| 3 | **The state column**, a foreign key to the state table, defaulting to the initial state | database, `<Doc>.<lifecycle>_status` | `Order.fulfillment_status` |
| 4 | **The action attribute**, which a button or client sets; not a stored column | the model, `<lifecycle>_action`, exposed to the API in `database/customize_models.py` | `fulfillment_action` |
| 5 | **One method per action** (`POST /api/<Doc>/<id>/<action>`) | `database/customize_models.py` | submit, approve_discount, reject_discount, ship, cancel |
| 6 | **One button per action**, shown by state | `ui/admin/admin.yaml`, `actions:` with `show_when` | 5 buttons |
| 7 | **One `Rule.state`**, with its routing conditions | `logic/logic_discovery/<process>/<use case>.py` | `order_fulfillment.py` |
| 8 | **Constants** the conditions use | database, `sys_config` | `discount_review_quantity` = 10 |
| 9 | **The rules around it:** checks and side effects on entering a state | the same logic file | needs an Item, manager approves, Ship needs Paid, lock |
| 10 | **A state diagram**, from the rule and its rows | `docs/requirements/Requirements Traceability Report.md` | shown after the prompt, above |

&nbsp;

The `sys_` prefix marks the state and transition tables as configuration, like `sys_config`: policy that the business edits as data, not daily transactions. It also groups them at the end of the Admin App menu.

&nbsp;

## The states, as data

The fulfillment state table has 5 rows: Started, Discount Review, Submitted, Shipped, Cancelled. `Order.fulfillment_status` is a foreign key to it, so it can't hold a state that doesn't exist, and the Admin App shows it as a lookup.

The transition table:

| from | action | to | condition |
|---|---|---|---|
| | | Started | |
| Started | submit | Discount Review | green |
| Started | submit | Submitted | |
| Discount Review | approve_discount | Submitted | |
| Discount Review | reject_discount | Submitted | |
| Submitted | ship | Shipped | |
| Started | cancel | Cancelled | |
| Discount Review | cancel | Cancelled | |
| Submitted | cancel | Cancelled | |

&nbsp;

How to read the rows:

- **No "from"** marks the initial state: a new Order is Started.
- **Two rows for (Started, submit)** route the action: the row with a condition is tried first, then the one without.
- **A condition is the name of a lambda.** `green` is just a label; the rule's `conditions=` maps it to a lambda (see the rule below): `green` is `lambda row: row.green_quantity > sys_config.discount_review_quantity` (10). It only chooses between routes: an Order whose green units pass 10 does not change state by itself; the condition is read when someone presses Submit. Order 6 has 11 green units, so Submit took it to Discount Review.

Payment has its own three rows: (none → Unpaid), (Unpaid, invoice → Invoiced), (Invoiced, pay → Paid).

The transitions are ordinary data, so the Admin App shows them:

![Fulfillment transitions in the Admin App](https://raw.githubusercontent.com/ApiLogicServer/Docs/main/docs/images/transitions/fulfillment-transitions.jpg)

&nbsp;

## The generated code

The build wrote each state as one `Rule.state`, and the rest of the requirements as ordinary rules, in `logic/logic_discovery/order_to_cash/`. Each file opens with its requirements, verbatim, as its docstring. Here is the fulfillment file after that (the imports are omitted). Before `Rule.state`, the same build hand-coded the state machine in about 250 lines of Python; now both files together are 97 lines, with no functions.

**logic/logic_discovery/order_to_cash/order_fulfillment.py:**
```python title="logic/logic_discovery/order_to_cash/order_fulfillment.py"
def declare_logic():
    """Business logic rules for Order Fulfillment use case."""

    # 1-6: Rule.state derives fulfillment_status from the transition rows of SysFulfillmentTransition.
    # fulfillment_action is the button pressed ('submit', 'approve_discount', ...): not a column. The Order's action
    # methods set it (or a PATCH of it), the rules below read it in the same transaction, and it is cleared after.
    Rule.state(column=models.Order.fulfillment_status, action="fulfillment_action", transitions=models.SysFulfillmentTransition,
               conditions={"green": lambda row: row.green_quantity > models.SysConfig.current().discount_review_quantity})

    # 2: green units, and at least one Item
    Rule.copy(derive=models.Item.green, from_parent=models.Product.green)
    Rule.sum(derive=models.Order.green_quantity, as_sum_of=models.Item.quantity, where=lambda row: row.green == True)
    Rule.count(derive=models.Order.item_count, as_count_of=models.Item)
    Rule.constraint(validate=models.Order, when_condition=lambda row: row.fulfillment_action == 'submit',
                    as_condition=lambda row: row.item_count > 0, error_msg="Order {row.id} must have at least one Item to be submitted", name="submit_needs_items")
    Rule.formula(derive=models.Order.date_submitted, as_expression=lambda row: datetime.now(), when_condition=lambda row: row.fulfillment_action == 'submit')

    # 3, 4: only a manager decides a discount; approve records who and when, and gives green Items the discount
    Rule.constraint(validate=models.Order, when_condition=lambda row: row.fulfillment_action in ('approve_discount', 'reject_discount'),
                    as_condition=lambda row: Security.current_user_has_role('manager'), error_msg="Only a manager may approve or reject a discount", name="discount_decision_by_manager")
    approving = lambda row: row.fulfillment_action == 'approve_discount'
    Rule.formula(derive=models.Order.approved_by, as_expression=lambda row: Security.current_user_name(), when_condition=approving)
    Rule.formula(derive=models.Order.date_approved, as_expression=lambda row: datetime.now(), when_condition=approving)
    Rule.formula(derive=models.Order.discount_percent, as_expression=lambda row: models.SysConfig.current().green_discount_percent, when_condition=approving)
    Rule.constraint(validate=models.Order, as_condition=lambda row, logic_row: row.fulfillment_action == 'approve_discount' or (not row.discount_percent if logic_row.is_inserted() else not logic_row.are_attributes_changed([models.Order.discount_percent])),
                    error_msg="Order {row.id}: the discount is set only by Approve Discount", name="discount_by_approval")
    Rule.formula(derive=models.Item.discount_percent, as_expression=lambda row: row.order.discount_percent if row.green == True else Decimal(0))
    Rule.constraint(validate=models.Item, as_condition=lambda row: row.discount_percent == (row.order.discount_percent if row.green == True else 0),
                    error_msg="Item {row.id}: the discount follows its Order (set only by Approve Discount)", name="item_discount_follows_order")

    # 5: ship needs Paid, and sets date_shipped
    Rule.constraint(validate=models.Order, when_condition=lambda row: row.fulfillment_status == 'Shipped',
                    as_condition=lambda row: row.payment_status == 'Paid', error_msg="Order {row.id} must be Paid before it is Shipped (it is {row.payment_status})", name="ship_needs_paid")
    Rule.formula(derive=models.Order.date_shipped, as_expression=lambda row: date.today(), when_condition=lambda row: row.fulfillment_status == 'Shipped')
    Rule.constraint(validate=models.Order, as_condition=lambda row, logic_row: row.fulfillment_action == 'ship' or (not row.date_shipped if logic_row.is_inserted() else not logic_row.are_attributes_changed([models.Order.date_shipped])),
                    error_msg="Order {row.id}: date_shipped is set only by Ship", name="date_shipped_by_ship")

    # 7: the lock - after Started, only the actions change the Order and its Items
    Rule.constraint(validate=models.Order,
                    as_condition=lambda row, logic_row: logic_row.is_inserted() or logic_row.old_row.fulfillment_status == 'Started' or not logic_row.are_attributes_changed([models.Order.notes, models.Order.customer_id, models.Order.CreatedOn, models.Order.item_count]),
                    error_msg="Order {row.id} is {row.fulfillment_status}: it can be changed only by its actions", name="order_locked")
    Rule.constraint(validate=models.Item,
                    as_condition=lambda row, logic_row: row.order.fulfillment_status == 'Started' or (not logic_row.is_inserted() and not logic_row.are_attributes_changed([models.Item.quantity, models.Item.product_id, models.Item.order_id])),
                    error_msg="Item {row.id}: its Order is {row.order.fulfillment_status}, so its Items can be changed only by its actions", name="item_locked")
```

Notes:

- **No events, and no functions.** Each line is a rule, and each rule names the column it derives or the check it makes.
- **The numbers in the comments** (`# 2:`, `# 3, 4:`) are the requirement numbers: each rule traces to its sentence.
- **`when_condition` on a formula sets a column when something happens** (LogicBank 1.35.2): the column is set on the change that makes the condition True, and kept after that. `date_submitted` is set on Submit, `date_shipped` on entering Shipped, and the approver, date and discount on Approve Discount. The diagrams and the report show them as "set on" their condition.
- **`when_condition` on a constraint** checks only that change: the checks on Submit and on the discount decision read the action (`row.fulfillment_action == 'submit'`), and the check on Ship reads the new state. Orders already in a state are not re-checked.
- **Who is asking** comes from the `Security` class that every project ships (`security/system/authorization.py`): `Security.current_user_has_role('manager')` gates the discount decision, and `Security.current_user_name()` records who approved. With no signed-in user the role check is False, so the rule is enforced, and the name is `public`.
- **The discount is an input, not a patch.** Approve Discount sets the Order's `discount_percent` (from `sys_config`); each green Item's `discount_percent` follows it, and the existing amount formula, sums, balance and credit check re-derive from it.
- **Guards on what actions set:** three constraints stop a PATCH from doing an action's job. The Order's discount changes only on Approve Discount (`discount_by_approval`), the ship date only on Ship (`date_shipped_by_ship`), and an Item's discount always equals its Order's (`item_discount_follows_order`: a formula whose inputs did not change is not re-derived, so a PATCH of the Item's column alone would otherwise be kept).
- **Settings in one line:** `SysConfig.current()` with no session uses the request's session, so a lambda reads the threshold and the discount percent directly.
- **Payment** is the same shape, in a few lines (`order_payment.py`):

**logic/logic_discovery/order_to_cash/order_payment.py:**
```python title="logic/logic_discovery/order_to_cash/order_payment.py"
def declare_logic():
    """Business logic rules for Order Payment use case."""

    # 1-3: Rule.state derives payment_status from the transition rows of SysPaymentTransition. payment_action is the
    # button pressed ('invoice', 'pay'): not a column; set by the Order's action methods (or a PATCH), then cleared.
    Rule.state(column=models.Order.payment_status, action="payment_action", transitions=models.SysPaymentTransition)

    # 2: invoice needs a Submitted Order
    Rule.constraint(validate=models.Order, when_condition=lambda row: row.payment_status == 'Invoiced',
                    as_condition=lambda row: row.fulfillment_status == 'Submitted', error_msg="Order {row.id} must be Submitted before it is Invoiced (it is {row.fulfillment_status})", name="invoice_needs_submitted")
```

&nbsp;

## Action Buttons, APIs

Each action is a button on the Order page. Only the actions allowed in the Order's current state are shown: here, an Order in Discount Review offers Approve Discount, Reject Discount and Cancel.

![Order in Discount Review, with its action buttons](https://raw.githubusercontent.com/ApiLogicServer/Docs/main/docs/images/transitions/order-actions.jpg)

A program or an AI agent can take the same actions, with the same checks, in either of two ways:

- **Call the action:** `POST /api/Order/6/approve_discount`. This is what the button does. Each action is named in Swagger, and to MCP.

    ```bash
    curl -X POST http://localhost:5656/api/Order/6/approve_discount \
      -H "Authorization: Bearer $TOKEN" \
      -H "Content-Type: application/vnd.api+json" \
      -d '{"meta": {"method": "approve_discount", "args": {}}}'
    ```

- **Set the action attribute:** `PATCH /api/Order/6` with `{"fulfillment_action": "approve_discount"}`. This is an ordinary update, so it can carry other changes in the same transaction.

    ```bash
    curl -X PATCH http://localhost:5656/api/Order/6 \
      -H "Authorization: Bearer $TOKEN" \
      -H "Content-Type: application/vnd.api+json" \
      -d '{"data": {"type": "Order", "id": "6",
                    "attributes": {"fulfillment_action": "approve_discount"}}}'
    ```

`$TOKEN` is a manager's token (Approve Discount is for managers only), e.g. user `sam` from the sample's Keycloak.

Either way, `Rule.state` changes the state, and a rejected action returns a 400 with the reason, such as "action ship is not allowed in fulfillment_status Started". The action methods, and the exposed action attribute, are in `database/customize_models.py`.

The buttons are declared in `ui/admin/admin.yaml`:

**ui/admin/admin.yaml:**
```yaml title="ui/admin/admin.yaml"
Order:
  actions:
  - name: approve_discount
    label: Approve Discount
    show_when: 'record["fulfillment_status"] == "Discount Review"'
```


**What a Submit does, in the log.** Pressing Submit on Order 2 writes this to the server log (trimmed: each line goes on to list the row's values):

**logs/als.log (Submit on Order 2):**
```text title="logs/als.log (Submit on Order 2)"
method submit args {}
Logic Phase:    ROW LOGIC     (sqlalchemy before_flush)
..Order[2] {Update - client}
..Order[2] {State fulfillment_status: Started --submit--> Submitted}
..Order[2] {Formula date_submitted}
....Item[2] {Update - Cascading order.fulfillment_status (,...)}
....Item[2] {Prune Formula: amount [['quantity', 'unit_price', 'discount_percent']]}
Logic Phase:    COMMIT LOGIC
Logic Phase:    AFTER_FLUSH LOGIC
```

- **`method submit`:** the button called the action method, which sets `fulfillment_action = 'submit'` and saves.
- **`Update - client`:** that save is an ordinary update of the Order, so the rules run.
- **`State ... Started --submit--> Submitted`:** `Rule.state` found the transition and set the new state.
- **`Formula date_submitted`:** the formula with `when_condition` stamped the time, because the action is Submit.
- **`Item[2] ... Cascading`:** the Items see their Order's change (the lock reads the state).
- **`Prune Formula: amount`:** the Item amount is not recalculated, because none of its inputs changed.

&nbsp;

## Creation

In the Manager, paste this into your AI assistant:

**Create the project:**
```text title="Create the project"
Create basic_demo_states from samples/prompts/basic_demo_states.prompt
```

It starts from the basic demo database, adds the tables and columns the states need, adds security (the manager role approves discounts), and writes the rules.

&nbsp;

## What to look at

- **The schema:** the state and transition tables the build added (`sys_fulfillment_state`, `sys_fulfillment_transition`, `sys_payment_state`, `sys_payment_transition`), and the new columns (green Products, the discount, who approved it).
- **The rules:** `logic/logic_discovery/order_to_cash/`. The prompt names a process (Order to Cash), so its use cases are grouped beneath it.
- **The report:** the [Requirements Traceability Report](https://apilogicserver.github.io/Docs/Behave-Logic_Report-bd-transitions) for this sample: each requirement, its rules, its logic diagram and its state diagram.
- **The tests:** `test/api_logic_server_behave/features/`: 37 scenarios, one Feature per requirement, with a `test_plan.md` per use case in `docs/requirements/`.
- **The judgment calls:** `docs/requirements/` holds `ad-libs.md`: every decision the AI made beyond the prompt, including how it implemented the actions.

&nbsp;

## Appendix - Work In Progress

This sample, and the work behind it, are under review. The sample is a blind rebuild from the prompt; its 37 scenarios pass.

&nbsp;

### Where to look

| What | Where |
|---|---|
| `Rule.state`: most of the review effort belongs here | LogicBank `logic_bank/extensions/state.py`; tests `examples/state_transitions` |
| Condition lambdas that take `(row, logic_row)` | LogicBank `rule_type/abstractrule.py`; `examples/condition_logic_row` |
| Formulas with `when_condition` | LogicBank `rule_type/formula.py`; `examples/formula_when` |
| The CE: recognizing states in a prompt, and building them | `prototypes/base/docs/training/logic_bank_api.md`, "Work in Progress, then Actions"; `logic_patterns.md` |
| State diagrams in the traceability report | `prototypes/base/test/api_logic_server_behave/requirements_traceability_report.py` |
| Action buttons in the Admin App | SRA `src/components/DynInstance.tsx` (`admin.yaml` `actions:`); `sra-test-plan.md` |
| Modernization: legacy action procedures map to `Rule.state` | `prototypes/manager/system/modernization/extraction.md` |

How `Rule.state` works, in brief:

- **The action is a transient attribute** (`fulfillment_action`), installed by the rule. Its setter calls `flag_modified` on the state column, so an action alone is an UPDATE and the rules run.
- **Routing:** several rows for one (from, action) are tried conditioned-first. A condition is a name; the rule's `conditions=` maps it to a lambda. A condition chooses a route; it never changes the state by itself.
- **Enforced on every path:** a new row starts in the initial state; an action needs a transition; setting the state directly needs a transition with no action.
- **Cleanup:** the action is cleared after flush, and on rollback (a rejected action must not repeat on the next commit).
- **Re-routing:** while an action is pending, the rule routes again each time the row's logic runs in that flush, so Items added in the same transaction as Submit are counted.

&nbsp;

### Design decisions to push back on

1. **Actions, or setting the state directly.** Setting the state needs a transition row with no action; an action lets the rules choose the next state. When both are possible for the same change, should the sample offer one, or is it right to let the data decide?
2. **Transitions are data, conditions are code.** The business can add or remove routes, but not change what `green` means. Right split?
3. **The lock ("no edits once Submitted") is not part of `Rule.state`.** It is a one-line constraint. Should the rule take a `locked_in=` list instead?
4. **One action attribute per state column** (`fulfillment_action`, `payment_action`), not one shared `action`. Avoids name collisions; costs one more name per state.
5. **Entry events can fire for a route that is later re-routed** in the same flush. Side effects (messages) belong in after-flush events, which see the final state. Acceptable, or should the rule defer entry events?
6. **Buttons are `@jsonapi_rpc` methods** added to the model in `customize_models.py`. Simple, discoverable in Swagger and MCP; but each action is code the build must write.
7. **SRA's `show_when` uses `eval`** on strings from `admin.yaml`. Fine for developer-owned files; fragile (YAML quoting).

&nbsp;

### Known gaps

- **Not yet verified:** opt-locking on a bare `POST .../submit`; the report's id-to-name lookup on a project with numeric state ids.
