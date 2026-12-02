---
title: Allocate Extension — Pattern Reference
description: Rule.Allocate for distributing an amount from a Provider to Recipients, creating Allocation junction rows. Covers single-level and cascade allocation.
source: Generic training for ApiLogicServer projects with GenAI integration
usage: AI assistants read this when detecting allocation / distribution patterns in a user prompt
version: 1.3
date: November 30, 2026
related:
  - logic_bank_api.md (full rule API)
  - logic_bank_patterns.md (general patterns)
  - https://github.com/valhuber/LogicBank/wiki/Sample-Project---Allocation
changelog:
  - 1.3 (November 30, 2026): Variant D, allocation over two rows (a line of the provider, and a detail under it pointing to the recipient), LogicBank >= 1.34.10; a requirement that names the allocation pattern is implemented with Allocate, or flagged 🔴
  - 1.0 (March 9, 2026): Extracted from logic_bank_api.md; added cascade variant and expanded signal phrases
  - 1.1 (March 9, 2026): Added real-world examples from LogicBank wiki; added wiki reference
  - 1.2 (March 9, 2026): 🚨 Fixed cascade timing pitfall in Variant C — Level-2 EarlyRowEvent fires BEFORE Level-1 copy/formula rules; allocators must pre-compute percent+amount; updated execution trace, allocator examples, and complete logic file to match verified production behaviour
---

# Allocate Extension — Pattern Reference

**Reference:** https://github.com/valhuber/LogicBank/wiki/Sample-Project---Allocation

=============================================================================
🌍 REAL-WORLD EXAMPLES — Why This Matters
=============================================================================

From the LogicBank wiki, Allocate has repeatedly replaced months of development:

| Domain | Pattern | Result |
|--------|---------|--------|
| **Budget → Departments → G/L** | State govt: projects allocated budget to depts, each dept cascades to GL | *Completed in a weekend; had been running for months* |
| **Bank Payment → Accounts** | Logistics company allocates bank payments to customer accounts | *Completed in a weekend; previously required 9 months* |
| **Benefits → Time Periods** | Unemployment system allocates benefits to time periods | *Eliminated hundreds of lines; minutes instead of seconds; was getting wrong answers* |
| **Bonus → Employees** | Dept receives bonus; allocated to employees | Classic proportional split |
| **Resources → Emergency Events** | Wildfire resources (personnel, bulldozers, aircraft) to incidents | Priority/availability-based |
| **Payment → Orders** | Customer pays multiple outstanding orders, oldest first | Classic draining allocation |

**The Budget → Depts → G/L example is a cascade** — exactly the same pattern as
Charge → ChargeDeptAllocation → ChargeGlAllocation in this project.

=============================================================================
🔍 PATTERN DETECTION — READ THIS FIRST
=============================================================================

**STOP before writing `Rule.copy` + `Rule.formula` for any distribution problem.**

Ask: *"Is a row being created (inserted), and does that insert need to automatically
create child rows that each receive a portion of the parent's amount?"*

If yes → **this is an Allocate pattern**.  Use `Allocate`, not `copy`/`formula`.

`copy` + `formula` derive values on rows that *already exist*.
`Allocate` *creates* the allocation rows, then rule chaining derives their values.

---

## Signal phrases — any of these in the domain prompt = use Allocate

### Classic (payment/budget style — draining)
- "allocate [payment/budget/bonus] to [orders/departments/employees]"
- "distribute [payment] across [recipients] [oldest/priority] first"
- "apply [payment] to outstanding [orders] until exhausted"
- "apply payment to invoices, oldest first"

### Proportional / percent-based (non-draining — all recipients get their full share)
- "distribute [charge/cost/expense/revenue] to [departments/GL accounts/buckets] by percent"
- "when [a charge/cost] is received, distribute to [departments/accounts]"
- "split [amount] across [recipients] according to their designated percentage"
- "[entity] covers [N]% of the cost"
- "allocate cost to departments, then each department allocates to its GL accounts"
- "charges flow to departments, then to general ledger accounts"
- "cascade allocation" / "two-level distribution" / "multi-level cost distribution"

**Key insight:** The difference between classic and proportional is only in the
`while_calling_allocator` function — the framework, schema, and `Allocate` declaration
are identical. Never use `copy`/`formula` as a substitute.

**🚨 A requirement that names the pattern ("Pattern: allocation", from an extraction, or any of the phrases above) is
implemented with `Allocate`, never with a hand-written loop in a row event.** The loop gives the same rows, but the
pattern is lost: a reviewer must read the loop to learn it is an allocation, and re-check the draining (order, what
remains, when to stop), while diagrams and reports show an event, not an allocation. With `Allocate`, what is left to
review is the two business decisions: who the recipients are, in what order (`recipients`), and what each gets (the
allocator). If the schema does not seem to fit, check Variant D. If `Allocate` really cannot express it, that is a 🔴
in ad-libs.md, not a 🟡 FYI. REAL CASE (an ERP modernization, Nov 2026): a payment's allocation to invoice
installments is two rows in the legacy schema; the build wrote the draining loop as a row event and noted "Allocate
not used" as FYI. LogicBank 1.34.10 added Variant D for it.

---

## Required import

```python
from logic_bank.extensions.allocate import Allocate
```

---

## Data model — 3 roles (same for all variants)

| Role | Example table | Key columns |
|------|--------------|-------------|
| Provider | Payment / Charge | Amount (the total to distribute) |
| Recipient | Order / ProjectFundingLine / DeptChargeDefinitionLine | AmountOwed or percent |
| Allocation (junction) | PaymentAllocation / ChargeDeptAllocation | AmountAllocated / amount, FK→Provider, FK→Recipient |

The allocation row usually has a foreign key to both. When it has a foreign key to the provider only, and a detail row
under it points to the recipient (common in legacy ERP schemas), use Variant D.

**► DB design conventions for junction tables — apply ALL rules from `docs/training/implement_requirements.md`:**
- `id INTEGER PRIMARY KEY AUTOINCREMENT` on every table
- `Numeric(15,2)` for monetary `amount` columns — never `Float` or `REAL`
- `Numeric(7,4)` for `percent` columns stored as whole numbers (e.g. 50.0 = 50%)
- Columns for every derived value (`percent`, `amount`) — LogicBank needs them to exist
- Integer FK columns to parents (not string codes) — required for `Rule.copy` traversal
- Use `Decimal` (not `float`) in formula lambdas to avoid IEEE 754 drift

---

=============================================================================
VARIANT A — Classic (draining) Allocation
e.g. Payments → Orders
=============================================================================

**Pattern:** Apply a payment to orders until the payment is exhausted.
Each order receives up to its `AmountOwed`; loop stops when `AmountUnAllocated` reaches 0.

**🚨 PITFALL — `server_default` on `AmountUnAllocated` breaks allocation:**
The allocator initializes `AmountUnAllocated` from `Amount` only when it is `None`.
If the DDL column has `DEFAULT 0`, SQLAlchemy sets it to `0` before `Allocate` fires —
so `min(0, AmountOwed) = 0` and nothing is allocated.

**Fix:** Add an `early_row_event` to explicitly initialize on insert:
```python
def init_amount_unallocated(row: models.Payment, old_row: models.Payment, logic_row: LogicRow):
    """Payment event: on insert, sets AmountUnAllocated = Amount so Allocate has a balance to drain."""
    if logic_row.ins_upd_dlt == "ins":
        row.AmountUnAllocated = row.Amount

# MUST be declared before Allocate:
Rule.early_row_event(on_class=models.Payment, calling=init_amount_unallocated)
```

**Required companion rules:**
```python
# AmountAllocated = min(what payment has left, what order still owes)
Rule.formula(derive=models.PaymentAllocation.AmountAllocated,
    as_expression=lambda row: min(row.Payment.AmountUnAllocated, row.Order.AmountOwed))

Rule.sum(derive=models.Order.AmountPaid, as_sum_of=models.PaymentAllocation.AmountAllocated)
Rule.formula(derive=models.Order.AmountOwed,
    as_expression=lambda row: row.AmountTotal - row.AmountPaid)
Rule.sum(derive=models.Customer.Balance, as_sum_of=models.Order.AmountOwed)
```

**Recipients function:**
```python
def unpaid_orders(provider: LogicRow):
    """Returns provider's Customer's Orders where AmountOwed > 0, oldest first."""
    customer = provider.row.Customer
    return provider.session.query(models.Order)\
        .filter(models.Order.AmountOwed > 0, models.Order.CustomerId == customer.Id)\
        .order_by(models.Order.OrderDate).all()
```

**Allocate declaration:**
```python
Allocate(provider=models.Payment,
         recipients=unpaid_orders,
         creating_allocation=models.PaymentAllocation)
```

**How it executes:**
1. Insert `Payment` → triggers `Allocate`
2. `Allocate` calls `unpaid_orders()` → sorted recipient list
3. For each Order: creates `PaymentAllocation` → rule chaining fires:
   - Formula → `AmountAllocated`; Sum → `AmountPaid`; Formula → `AmountOwed`; Sum → `Customer.Balance`
4. `AmountUnAllocated` decremented after each; loop stops when 0

---

=============================================================================
VARIANT B — Proportional (percent-based, non-draining) Allocation
e.g. Charges → Departments
=============================================================================

**Pattern:** When a charge is inserted, create one allocation row per recipient (e.g.
each `ProjectFundingLine`). Every recipient gets its full designated percentage — there
is no draining; all recipients are always processed.

**How it differs from Variant A:**
- No `AmountUnAllocated` needed on the Provider
- `while_calling_allocator` always returns `True` (never stops early)
- The formula uses `percent / 100` instead of `min(remaining, owed)`

**Required companion rules:**
```python
# percent is frozen from the funding line at charge time
Rule.copy(derive=models.ChargeDeptAllocation.percent,
          from_parent=models.ProjectFundingLine.percent)

# amount = charge.amount × percent / 100
Rule.formula(derive=models.ChargeDeptAllocation.amount,
    as_expression=lambda row:
        row.charge.amount * row.percent / Decimal(100)
        if row.charge and row.percent is not None else Decimal(0))

# roll up to audit total on the provider
Rule.sum(derive=models.Charge.total_distributed_amount,
         as_sum_of=models.ChargeDeptAllocation.amount)
```

**Recipients function:**
```python
def funding_lines_for_charge(provider: LogicRow):
    """Returns all ProjectFundingLines for this charge's project."""
    project = provider.row.project
    pfd = project.project_funding_definition if project else None
    if pfd is None:
        return []
    return provider.session.query(models.ProjectFundingLine)\
        .filter(models.ProjectFundingLine.project_funding_definition_id == pfd.id)\
        .all()
```

**Custom allocator — sets dept/FK fields and always continues:**
```python
def allocate_charge_to_dept(allocation_logic_row, provider_logic_row) -> bool:
    """
    Percent-based allocator: set allocation fields, insert, always return True.
    No draining — all recipients always receive their designated share.
    """
    allocation = allocation_logic_row.row
    funding_line = allocation_logic_row.row.project_funding_line  # linked by link()

    allocation.department_id = funding_line.department_id
    allocation.dept_charge_definition_id = funding_line.dept_charge_definition_id

    allocation_logic_row.insert(reason="Allocate charge to dept")
    return True  # always process all recipients
```

**Allocate declaration:**
```python
Allocate(provider=models.Charge,
         recipients=funding_lines_for_charge,
         creating_allocation=models.ChargeDeptAllocation,
         while_calling_allocator=allocate_charge_to_dept)
```

---

=============================================================================
VARIANT C — Cascade (two-level) Allocation
e.g. Charges → Departments → GL Accounts
=============================================================================

**Pattern:** Level-1 `Allocate` creates `ChargeDeptAllocation` rows (one per dept).
Each inserted `ChargeDeptAllocation` triggers a Level-2 `Allocate` that creates
`ChargeGlAllocation` rows (one per GL account line in that dept's charge definition).

**Why cascade works automatically:**
Each `ChargeDeptAllocation` insert is processed by LogicBank rule chaining.
The Level-2 `Allocate` is declared as an `EarlyRowEvent` on `ChargeDeptAllocation`,
so it fires as part of that same insert chain — no explicit orchestration needed.

**Level-1 companion rules** (same as Variant B above):
```python
Rule.copy(derive=models.ChargeDeptAllocation.percent,
          from_parent=models.ProjectFundingLine.percent)
Rule.formula(derive=models.ChargeDeptAllocation.amount,
    as_expression=lambda row:
        row.charge.amount * row.percent / Decimal(100)
        if row.charge and row.percent is not None else Decimal(0))
Rule.sum(derive=models.Charge.total_distributed_amount,
         as_sum_of=models.ChargeDeptAllocation.amount)
```

**Level-2 companion rules:**
```python
Rule.copy(derive=models.ChargeGlAllocation.percent,
          from_parent=models.DeptChargeDefinitionLine.percent)
Rule.formula(derive=models.ChargeGlAllocation.amount,
    as_expression=lambda row:
        row.charge_dept_allocation.amount * row.percent / Decimal(100)
        if row.charge_dept_allocation and row.percent is not None else Decimal(0))
```

**Level-2 recipients function:**
```python
def charge_def_lines_for_dept_allocation(provider: LogicRow):
    """Returns DeptChargeDefinitionLines for this dept allocation's charge definition."""
    funding_line = provider.row.project_funding_line
    if funding_line is None or funding_line.dept_charge_definition_id is None:
        return []
    return provider.session.query(models.DeptChargeDefinitionLine)\
        .filter(models.DeptChargeDefinitionLine.dept_charge_definition_id ==
                funding_line.dept_charge_definition_id)\
        .all()
```

**🚨 PITFALL — Cascade timing: Level-2 allocator fires BEFORE Level-1 copy/formula rules**

In a cascade, the Level-2 `Allocate` fires as an `EarlyRowEvent` on the Level-1 allocation row —
before `Rule.copy` and `Rule.formula` have run on that row. This means when `allocate_dept_to_gl`
reads `provider_logic_row.row.amount` (the `ChargeDeptAllocation.amount`), it sees `0`.
Consequently every `ChargeGlAllocation.amount` formula also computes to `0`.

**Fix — pre-compute percent AND amount in BOTH allocators before calling `insert()`:**

```
Actual execution order for each ChargeDeptAllocation insert:
  1. allocate_charge_to_dept() called  ← Level-1 allocator runs first
     (pre-set: percent=60, amount=60,000)
  2. allocate_dept_to_gl() called       ← Level-2 allocator runs BEFORE copy/formula below
     reads dept_alloc.amount  → must already be set in step 1
  3. Rule.copy  → ChargeDeptAllocation.percent  (overrides, same value)
  4. Rule.formula → ChargeDeptAllocation.amount (overrides, same value)
  5. Rule.copy  → ChargeGlAllocation.percent    (overrides from defn_line)
  6. Rule.formula → ChargeGlAllocation.amount   (reads dept_alloc.amount — now correct)
```

**Level-1 allocator — must pre-compute percent AND amount:**
```python
def allocate_charge_to_dept(allocation_logic_row, provider_logic_row) -> bool:
    """Allocator: creates one department allocation per project funding line, sized by the
    line's percent of the charge amount (Level 1 of the charge cascade)."""
    allocation = allocation_logic_row.row
    funding_line = allocation_logic_row.row.project_funding_line  # linked by link()
    charge = provider_logic_row.row

    allocation.department_id = funding_line.department_id
    allocation.dept_charge_definition_id = funding_line.dept_charge_definition_id
    # Pre-compute so Level-2 allocator reads correct amount (fires before copy/formula)
    allocation.percent = funding_line.percent
    allocation.amount = (
        Decimal(str(charge.amount or 0)) * Decimal(str(funding_line.percent or 0)) / Decimal(100)
    )
    allocation_logic_row.insert(reason="Allocate charge to dept")
    return True
```

**Level-2 allocator — reads pre-computed amount from provider:**
```python
def allocate_dept_to_gl(allocation_logic_row, provider_logic_row) -> bool:
    """Allocator: creates one GL account allocation per dept charge definition line, sized by
    the line's percent of the department allocation (Level 2 of the charge cascade)."""
    allocation = allocation_logic_row.row
    defn_line = allocation_logic_row.row.dept_charge_definition_line  # linked by link()
    dept_alloc = provider_logic_row.row  # amount already set by Level-1 allocator above

    allocation.gl_account_id = defn_line.gl_account_id
    # Pre-compute so ChargeGlAllocation.amount formula sees correct value
    allocation.percent = defn_line.percent
    allocation.amount = (
        Decimal(str(dept_alloc.amount or 0)) * Decimal(str(defn_line.percent or 0)) / Decimal(100)
    )
    allocation_logic_row.insert(reason="Allocate dept amount to GL")
    return True
```

**Level-2 Allocate declaration:**
```python
Allocate(provider=models.ChargeDeptAllocation,
         recipients=charge_def_lines_for_dept_allocation,
         creating_allocation=models.ChargeGlAllocation,
         while_calling_allocator=allocate_dept_to_gl)
```

**Complete execution trace for one Charge insert:**
```
INSERT Charge($100,000)
  → Level-1 Allocate fires (EarlyRowEvent on Charge)
  → funding_lines_for_charge() → [FedLine(60%), StateLine(40%)]
  → For each funding line:

      allocate_charge_to_dept() called:
        allocation.percent = 60   ← pre-set BEFORE insert
        allocation.amount  = 60,000  ← pre-set BEFORE insert
        INSERT ChargeDeptAllocation(dept=Fed, percent=60, amount=60,000)

          ← Level-2 fires immediately (EarlyRowEvent) BEFORE copy/formula below:
          allocate_dept_to_gl() reads dept_alloc.amount = 60,000  ✓ (pre-set above)
          → INSERT ChargeGlAllocation(gl=FedLabor, percent=60×0.6=36, amount=36,000)
          → INSERT ChargeGlAllocation(gl=FedEquip, percent=60×0.4=24, amount=24,000)

          ← THEN copy/formula run on ChargeDeptAllocation (confirm/overwrite same values):
          Rule.copy  → ChargeDeptAllocation.percent = 60
          Rule.formula → ChargeDeptAllocation.amount = 60,000
          Rule.copy  → ChargeGlAllocation.percent = 60, 40 (from defn lines)
          Rule.formula → ChargeGlAllocation.amount (reads 60,000 — correct)

      allocate_charge_to_dept() called:
        allocation.percent = 40, amount = 40,000
        INSERT ChargeDeptAllocation(dept=State, percent=40, amount=40,000)
          → INSERT ChargeGlAllocation(gl=StateOps,   percent=70, amount=28,000)
          → INSERT ChargeGlAllocation(gl=StateAdmin, percent=30, amount=12,000)

  → Rule.sum → Charge.total_distributed_amount = 100,000 ✓
```

**🚨 PITFALL — Cross-file event ordering: `early_row_event` vs `Allocate` on the same class**

`Allocate` is internally a subclass of `EarlyRowEvent`. LogicBank fires early events in registration
order (plain list append). `auto_discovery` loads files via `os.walk()`, whose order is **not
guaranteed** across files. If your AI fuzzy-match event and your `Allocate` are in separate files,
`Allocate` may be registered first and fire before the AI has set `project_id` — silently returning
an empty recipient list and allocating nothing.

**Two ordering facts to know:**
- **Within a single `declare_logic()`:** registration order = declaration order (guaranteed).
- **Across files:** order is determined by `os.walk()` and is non-deterministic.

**Fix:** Import the AI handler into the Allocate file and declare its `early_row_event` as the
**first statement** of `declare_logic()`, before any `Allocate(...)` call:

```python
# In charge_distribution.py — import handler from the AI file
from logic.logic_discovery.ai_requests.project_identification import identify_project_for_charge

def declare_logic():
    # ── AI project identification — registered FIRST so it fires before Allocate ──
    # Do NOT rely on auto_discovery file order for this — declare explicitly here.
    Rule.early_row_event(on_class=models.Charge, calling=identify_project_for_charge)

    # ... companion rules ...

    # Level-1 Allocate fires AFTER the AI event above (same declare_logic, later in list)
    Allocate(provider=models.Charge, ...)
```

The `project_identification.py` file's own `declare_logic()` only registers the `SysProjectReq`
handler (a different class) — no ordering conflict there.

---

**🚨 PITFALL — SQLAlchemy relationship proxy not refreshed after programmatic FK set**

When an `early_row_event` sets `row.project_id = matched_id`, SQLAlchemy does **not**
auto-refresh the `row.project` relationship proxy. If the recipient function then accesses
`provider.row.project`, it sees `None` — silently returning an empty list and skipping
all allocations, with no error.

**Fix:** In recipient functions, when `project_id` may have been set programmatically,
use an explicit session query instead of relationship traversal:

```python
# ❌ WRONG — row.project is None when project_id was set by an early_row_event
def funding_lines_for_charge(provider: LogicRow):
    project = provider.row.project          # None if set programmatically!
    pfd = project.project_funding_definition if project else None
    ...

# ✅ CORRECT — explicit query always works
def funding_lines_for_charge(provider: LogicRow):
    project_id = provider.row.project_id   # read scalar FK (always current)
    if not project_id:
        return []
    project = provider.session.query(models.Project)\
        .filter(models.Project.id == project_id).first()
    if not project or not project.project_funding_definition_id:
        return []
    return provider.session.query(models.ProjectFundingLine)\
        .filter(models.ProjectFundingLine.project_funding_definition_id ==
                project.project_funding_definition_id).all()
```

---

**Complete logic file** (`logic/logic_discovery/charge_distribution.py`):
```python
from decimal import Decimal
from logic_bank.logic_bank import Rule
from logic_bank.extensions.allocate import Allocate
from logic_bank.exec_row_logic.logic_row import LogicRow
from database import models


# ── Recipients ───────────────────────────────────────────────────────────────

def funding_lines_for_charge(provider: LogicRow):
    """Level-1: ProjectFundingLines for this charge's project."""
    project = provider.row.project
    pfd = project.project_funding_definition if project else None
    if pfd is None:
        return []
    return provider.session.query(models.ProjectFundingLine)\
        .filter(models.ProjectFundingLine.project_funding_definition_id == pfd.id)\
        .all()


def charge_def_lines_for_dept_allocation(provider: LogicRow):
    """Level-2: DeptChargeDefinitionLines for this dept allocation's charge definition."""
    funding_line = provider.row.project_funding_line
    if funding_line is None or funding_line.dept_charge_definition_id is None:
        return []
    return provider.session.query(models.DeptChargeDefinitionLine)\
        .filter(models.DeptChargeDefinitionLine.dept_charge_definition_id ==
                funding_line.dept_charge_definition_id)\
        .all()


# ── Custom allocators ────────────────────────────────────────────────────────

def allocate_charge_to_dept(allocation_logic_row, provider_logic_row) -> bool:
    """Level-1: pre-compute percent+amount BEFORE insert so Level-2 reads correct values."""
    allocation = allocation_logic_row.row
    funding_line = allocation_logic_row.row.project_funding_line
    charge = provider_logic_row.row
    allocation.department_id = funding_line.department_id
    allocation.dept_charge_definition_id = funding_line.dept_charge_definition_id
    allocation.percent = funding_line.percent
    allocation.amount = (
        Decimal(str(charge.amount or 0)) * Decimal(str(funding_line.percent or 0)) / Decimal(100)
    )
    allocation_logic_row.insert(reason="Allocate charge to dept")
    return True


def allocate_dept_to_gl(allocation_logic_row, provider_logic_row) -> bool:
    """Level-2: provider amount already pre-set by Level-1 allocator above."""
    allocation = allocation_logic_row.row
    defn_line = allocation_logic_row.row.dept_charge_definition_line
    dept_alloc = provider_logic_row.row
    allocation.gl_account_id = defn_line.gl_account_id
    allocation.percent = defn_line.percent
    allocation.amount = (
        Decimal(str(dept_alloc.amount or 0)) * Decimal(str(defn_line.percent or 0)) / Decimal(100)
    )
    allocation_logic_row.insert(reason="Allocate dept amount to GL")
    return True


# ── Logic declarations ───────────────────────────────────────────────────────

def declare_logic():

    # Constraint: charge requires active funding definition
    Rule.constraint(
        validate=models.Charge,
        as_condition=lambda row: (
            row.project is None
            or row.project.project_funding_definition is None
            or row.project.project_funding_definition.is_active == 1
        ),
        error_msg="Charges may only be posted to projects with an active ProjectFundingDefinition"
    )

    # Level-1 companion rules
    Rule.copy(derive=models.ChargeDeptAllocation.percent,
              from_parent=models.ProjectFundingLine.percent)
    Rule.formula(derive=models.ChargeDeptAllocation.amount,
        as_expression=lambda row:
            row.charge.amount * row.percent / Decimal(100)
            if row.charge and row.percent is not None else Decimal(0))
    Rule.sum(derive=models.Charge.total_distributed_amount,
             as_sum_of=models.ChargeDeptAllocation.amount)

    # Level-2 companion rules
    Rule.copy(derive=models.ChargeGlAllocation.percent,
              from_parent=models.DeptChargeDefinitionLine.percent)
    Rule.formula(derive=models.ChargeGlAllocation.amount,
        as_expression=lambda row:
            row.charge_dept_allocation.amount * row.percent / Decimal(100)
            if row.charge_dept_allocation and row.percent is not None else Decimal(0))

    # Level-1 Allocate — Charge → ChargeDeptAllocation
    Allocate(provider=models.Charge,
             recipients=funding_lines_for_charge,
             creating_allocation=models.ChargeDeptAllocation,
             while_calling_allocator=allocate_charge_to_dept)

    # Level-2 Allocate — ChargeDeptAllocation → ChargeGlAllocation (cascade: fires automatically)
    Allocate(provider=models.ChargeDeptAllocation,
             recipients=charge_def_lines_for_dept_allocation,
             creating_allocation=models.ChargeGlAllocation,
             while_calling_allocator=allocate_dept_to_gl)
```


=============================================================================
VARIANT D — Allocation over two rows (LogicBank >= 1.34.10)
e.g. Payment → payment lines, each with a detail pointing to an invoice installment
=============================================================================

**Pattern:** the same draining (or proportional) allocation, but no single row has both parents. The row Allocate
creates (a payment line) is a child of the provider only; a detail row under it points to the recipient. Legacy ERP
schemas often look like this, because a line can also carry several details, a G/L item or credit with no recipient.
Keep the schema (it is the legacy database) and use Allocate with:
- `creating_allocation` = the line (Allocate links it to the provider; it has no relationship to the recipient, so
  Allocate does not link that)
- an allocator with THREE parameters: it receives the recipient, inserts the line, then inserts the detail under it
  pointing to the recipient

```python
def open_installments(provider):
    """Recipients: the customer's installments with something still due, oldest first."""
    payment = provider.row
    rows = provider.session.query(models.Installment).filter(models.Installment.customer_id == payment.customer_id) \
        .order_by(models.Installment.due).all()
    return [each for each in rows if (each.amount or 0) > (each.paid_amount or 0)]


def allocate_to_installment(line_logic_row, payment_logic_row, installment) -> bool:
    """Allocator: the payment line takes the smaller of what the installment still owes and what the payment has
    left, as one detail pointing to the installment; returns whether the payment has money left."""
    payment = payment_logic_row.row
    if payment.amount_unallocated is None:
        payment.amount_unallocated = payment.amount
    take = min(D(installment.amount) - D(installment.paid_amount), D(payment.amount_unallocated))
    line_logic_row.insert(reason="Allocate payment line")
    detail_logic_row = line_logic_row.new_logic_row(models.LineDetail)
    detail_logic_row.link(to_parent=line_logic_row)
    detail_logic_row.row.installment = installment
    detail_logic_row.row.amount = take
    detail_logic_row.insert(reason="Allocate line detail")
    payment.amount_unallocated = D(payment.amount_unallocated) - take
    return payment.amount_unallocated > 0


Rule.sum(derive=models.PaymentLine.amount, as_sum_of=models.LineDetail.amount)
Rule.sum(derive=models.Payment.allocated_amount, as_sum_of=models.PaymentLine.amount)
Rule.sum(derive=models.Installment.paid_amount, as_sum_of=models.LineDetail.amount)
Allocate(provider=models.Payment, recipients=open_installments, creating_allocation=models.PaymentLine,
         while_calling_allocator=allocate_to_installment, name="allocate_payment")
```

When the allocation should run only in some cases (eg a draft payment that has no lines yet, or a setting that turns
automatic allocation off), put the test in `recipients`: no recipients, no allocation. Test: LogicBank
`examples/allocate_two_rows`.
