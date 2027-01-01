# Subsystem Creation - Architectural Principles

## When to Use This Guide

Read this when creating **multiple related tables with business logic** - for example:
- Complete subsystems (customs, billing, inventory, HR)
- Complex domains (tariff calculations, order processing, financial transactions)
- Systems involving multiple entities and calculations

**Not for**: Adding single columns or simple CRUD tables without logic.

---

## Governing Principle: Prompt Spec = Floor, Not Ceiling

**Mandatory Step 0: Plan Before Coding (Create a Todo List)**
Before generating any database schema or DDL, you MUST create a structured plan (use `manage_todo_list` if available, or write out a checklist). Your plan must explicitly inventory:
1. Which lookup tables are missing but implied by the domain?
2. Which derived columns (sums, formulas) need to be added to support downstream LogicBank rules?
If you skip this planning step, you will be forced into procedural workarounds later.
3. Which **logic patterns** does each requirement describe, named or not (states, audit, stamping, types, disbursal,
   constants...)? Read `docs/context/logic_patterns.md` (and any `logic_patterns_*.md`); each pattern's schema goes on
   the DDL list.

**This is the most important principle in this guide.**

When a prompt provides an explicit column list, table spec, or FK wiring — interpret it as the **minimum anchor**: the fields the author needed to specify to ensure correct structure. It is **not a complete design**.

The prompt author is a domain expert. They wrote only what they needed to control. They omitted fields they consider "obvious" — standard rate/amount/date columns for the domain, validation constraints, audit fields. Treat omissions as **"expected by a domain expert"**, not as **"not required"**.

**Always apply domain knowledge to flesh out beyond the spec:**
- Add domain-standard fields the spec didn't mention (e.g., `base_duty_rate` on a tariff HS code table, `effective_date` on a rate table)
- Domain-floor constraints (`quantity > 0`, `unit_price`/`unit_value > 0` on a line item): do NOT add them silently (rule 8: never ad-lib business logic). List each one under 🔴 Review Required in ad-libs.md as "not added: the spec does not state it; say so if you want it"
- Add `Rule.sum` for every numeric child column that rolls up to a header — always
- Add audit/traceability columns where domain convention expects them

**The failure mode to avoid:** receiving `HSCodeRate (hs_code PK, surtax_rate)` and implementing exactly two columns, stopping there. A CBSA tariff code table without `base_duty_rate` is incomplete by domain standards — the spec listed what it needed to anchor, not everything the table needs.

> *Explicit specs buy structural correctness (FK wiring, table names). Domain knowledge buys completeness (fields, constraints, rules). Both must be active simultaneously.*

---

## Part 1: Data Model Principles

### Money Columns Are NUMERIC(15,2), Not REAL

Any column holding a currency amount (`salary`, `amount`, `budget`, `*_total`, `*_dues`, `*_stipend`, `balance`) is
`NUMERIC(15,2)` in the DDL (`Numeric(15, 2)` in the generated `models.py`), not `REAL`/`Float`. Binary floating point
cannot represent most cents exactly, so sums drift and a budget or credit-limit comparison can fail by a fraction of a
cent. Rates, percentages and counts (`dues_rate`, `tax_rate`, `hours_worked`) may stay `REAL`.

In rule code, money arithmetic uses `Decimal`; convert any `REAL` operand with `Decimal(str(x))`:

```python
return Decimal(str(row.hours_worked or 0)) * Decimal(str(row.hourly_rate or 0))   # REAL * REAL -> Decimal
return (row.base_salary or Decimal(0)) + (row.commission_total or Decimal(0))      # NUMERIC + NUMERIC
```

---

### Always Use Autoincrement Primary Keys

**✅ CORRECT:**
```python
class CustomsEntry(Base):
    __tablename__ = 'customs_entry'
    
    id = Column(Integer, primary_key=True, autoincrement=True)  # ← CRITICAL
    entry_number = Column(String, nullable=False)
    # ... other fields
```

**❌ WRONG:**
```python
class CustomsEntry(Base):
    __tablename__ = 'customs_entry'
    
    id = Column(Integer, primary_key=True)  # Missing autoincrement!
```

**Why this matters:**
- SQLite requires explicit `autoincrement=True` for proper auto-increment behavior
- Prevents ID conflicts and insertion errors
- Standard across all database engines

### Create Columns for Derived Values

If business logic calculates a value, **create a column for it in the model**.

**✅ CORRECT:**
```python
class CustomsEntry(Base):
    # Input fields
    customs_value = Column(DECIMAL, nullable=False)
    
    # Calculated fields - CREATE COLUMNS
    base_duty_amount = Column(DECIMAL)      # Will be calculated by rules
    surtax_amount = Column(DECIMAL)          # Will be calculated by rules
    duty_paid_value = Column(DECIMAL)        # Will be calculated by rules
    gst_amount = Column(DECIMAL)             # Will be calculated by rules
    total_duty_tax = Column(DECIMAL)         # Will be calculated by rules
```

**❌ WRONG:**
```python
class CustomsEntry(Base):
    customs_value = Column(DECIMAL, nullable=False)
    # Missing columns for calculated values - formulas will fail!
```

**Why this matters:**
- Rules need columns to populate
- Enables querying/filtering on calculated values
- Provides audit trail of calculations

### Table Naming Conventions

**✅ CORRECT:**
```python
class Customer(Base):           # Singular, capitalized
    __tablename__ = 'customer'  # Lowercase table name
    
class CustomsEntry(Base):       # Singular, capitalized, CamelCase
    __tablename__ = 'customs_entry'  # Lowercase, snake_case
```

**❌ WRONG:**
```python
class Customers(Base):          # Plural - wrong!
class customs_entry(Base):      # Lowercase class - wrong!
```

### Create Lookup Tables for Rates, Classifications, and Schedules

**Default to lookup tables whenever domain data is classifiable, rate-driven, or schedule-defined.**

This is the most commonly missed structural decision. When a prompt describes eligibility rules, tax rates, or schedule membership, the instinct is to store those as boolean flags or hardcoded constants on the transactional row. This is wrong — it belongs in a lookup table.

**Create a lookup table when:**
- A value could change over time (tax rate, surtax rate, threshold)
- Membership in a set needs to be enforced (HS codes in a tariff schedule, country eligibility)
- A classification drives downstream logic (province → tax rate, HS code → surtax rate)
- You find yourself writing `if row.country_code == "CN"` or `is_subject_steel = True` as user-entered flags

**❌ WRONG — booleans and constants instead of lookup tables:**
```python
# Transactional row carries classification flags — no enforcement, no maintainability
class CustomsEntry(Base):
    is_subject_steel    = Column(Integer)   # user enters True/False manually
    is_subject_aluminum = Column(Integer)   # no link to actual schedule
    # Rate hardcoded in Python: _SURTAX_RATE = 0.25
```

**✅ CORRECT — lookup tables own the classification and rates:**
```python
class HsCodeSchedule(Base):
    """SOR/2025-154 Schedule — seeded with all listed HS codes"""
    __tablename__ = 'hs_code_schedule'
    id              = Column(Integer, primary_key=True, autoincrement=True)
    hs_code         = Column(String, nullable=False, unique=True)
    is_subject_steel    = Column(Integer, server_default=text("0"))
    is_subject_aluminum = Column(Integer, server_default=text("0"))
    surtax_rate     = Column(Numeric(8, 6), server_default=text("0.25"))
    description     = Column(String)

class CustomsEntry(Base):
    hs_code_id      = Column(ForeignKey('hs_code_schedule.id'), nullable=False)
    # Rule.copy derives these — no manual flags, schedule enforced by FK
    is_subject_steel    = Column(Integer)
    is_subject_aluminum = Column(Integer)
    surtax_rate         = Column(Numeric(8, 6))

    hs_code_schedule : Mapped["HsCodeSchedule"] = relationship(...)
```

```python
# Logic: copy from lookup, then use in formulas
Rule.copy(derive=models.CustomsEntry.is_subject_steel,
          from_parent=models.HsCodeSchedule.is_subject_steel)
Rule.copy(derive=models.CustomsEntry.surtax_rate,
          from_parent=models.HsCodeSchedule.surtax_rate)
```

**Benefits:**
- ✅ Schedule changes = data updates, not code changes
- ✅ `Rule.copy` derives flags automatically — no manual entry, no errors
- ✅ Admin UI shows FK dropdown — users pick from valid HS codes, can't mistype
- ✅ Rate changes (e.g. 25% → 30%) = one row update, all entries recalculate automatically
- ✅ Referential integrity enforced at DB level

**Common lookup tables by domain:**

| Domain | Lookup tables to create |
|---|---|
| Customs / tariff | `HsCodeRate`, `CountryRate`, `ProvinceTax` |
| CN 25-28 surtax | `HsCodeSchedule` (Parts 1 & 2 of SOR/2025-154) |
| Billing / invoicing | `ProductRate`, `TaxJurisdiction` |
| HR / payroll | `BenefitPlan`, `TaxBracket`, `Department` |

**Seeding:** Lookup tables must be seeded with known values in `alp_init.py`. They are reference data, not transactional data.

**Jurisdiction/rate lookup tables — single `tax_rate` column:**  
When creating a province, state, tax zone, or country rate table, use a **single pre-combined `tax_rate` column** per row. The row encodes the jurisdiction's combined obligation — Ontario 0.13 (HST), BC 0.12 (GST+PST), Alberta 0.05 (GST only). Never split into `gst_rate`, `pst_rate`, `hst_rate`, `tax_type` columns to model *why* rates differ by jurisdiction.

The phrase **"sales tax or HST where applicable"** or **"VAT where applicable"** in a prompt describes *rate variation across jurisdictions* — it is not an instruction to create multiple columns. One row per jurisdiction, one `tax_rate` column:

```python
# ✅ CORRECT — single combined rate per jurisdiction
class Province(Base):
    __tablename__ = 'province'
    id            = Column(Integer, primary_key=True, autoincrement=True)
    province_code = Column(String(2), unique=True, nullable=False)  # natural key
    province_name = Column(String(100))
    tax_rate      = Column(Numeric(8, 4), nullable=False)  # e.g. 0.13 for Ontario HST

# ❌ WRONG — conditional columns instead of combined rate
class Province(Base):
    gst_rate  = Column(Numeric)   # 5% everywhere — redundant
    pst_rate  = Column(Numeric)   # varies or 0
    hst_rate  = Column(Numeric)   # 13% or 15% or 0
    tax_type  = Column(String)    # "HST" / "GST+PST" — logic in data, not rules
```

---

### Lookup References: Use FK Integers, Not String Codes

When the prompt supplies lookup values as codes or names ("province code", "country of origin", "hs code", "customer name"), the transactional table stores these as **FK integer columns pointing to the lookup table's autonum `id`**. The string code/name stays only on the lookup table parent row.
> **🔑 FK inventory belongs in schema design, not logic authoring.**  
> Before writing any DDL, scan the domain spec for every phrase that identifies a lookup entity (country, province, HS code, product, classification). For each one, name the integer FK column and add it to the DDL now. Once `models.py` is generated with those FK columns, SQLAlchemy creates the relationship and `Rule.copy` works naturally.  
> **If you find a `String` code column during logic writing, step 4b was skipped** — add the FK column via DDL + `rebuild-from-database`, then wire `Rule.copy`.
>
> **🚨 FK SCAN — verification before writing any Rule.copy:**  
> For each lookup value used in a lambda, confirm that the transactional table has an integer FK column to the lookup table (not a `String` code). A `String` column means the FK inventory step was skipped; fix the schema first.
**Gate — apply this when:** the value identifies a known lookup entity (country, province, HS code, product, customer).  
**Don't apply when:** the value is free text (description, notes, broker name, address line).

**✅ CORRECT — FK integers on the transactional table:**
```python
class SurtaxOrder(Base):
    __tablename__ = 'surtax_order'
    id = Column(Integer, primary_key=True, autoincrement=True)

    # Lookup references — FK integers, NOT string codes
    country_origin_id = Column(ForeignKey('country_origin.id'), nullable=False)
    province_id       = Column(ForeignKey('province.id'), nullable=False)

    # Free text — String is correct here
    importer_name = Column(String(200))
    notes         = Column(String)

    # Relationships — enable Rule.copy to traverse to parent columns
    country_origin : Mapped["CountryOrigin"] = relationship(back_populates="SurtaxOrderList")
    province       : Mapped["Province"]      = relationship(back_populates="SurtaxOrderList")

class SurtaxLineItem(Base):
    __tablename__ = 'surtax_line_item'
    id             = Column(Integer, primary_key=True, autoincrement=True)
    surtax_order_id = Column(ForeignKey('surtax_order.id'), nullable=False)
    hs_code_id      = Column(ForeignKey('hs_code_rate.id'), nullable=False)  # FK, not String

    hs_code_rate : Mapped["HSCodeRate"] = relationship(back_populates="SurtaxLineItemList")
```

**❌ WRONG — string codes stored directly on the transactional row:**
```python
class SurtaxOrder(Base):
    country_of_origin = Column(String)  # ← "DE", "US" stored as text
    province_code     = Column(String)  # ← "ON", "BC" stored as text
    # No relationships → Rule.copy impossible → forces early_row_event + session.query()
```

**Why this matters:**
- FK relationships are what `Rule.copy` traverses: `Rule.copy(derive=SurtaxLineItem.surtax_rate, from_parent=HSCodeRate.surtax_rate)` requires `hs_code_id FK → HSCodeRate.id`
- Text code storage = no parent relationship = no `Rule.copy` = forced `early_row_event + session.query()` = nested-flush risk
- Admin App auto-generates FK dropdowns for free — users pick from a list rather than typing codes
- Referential integrity enforced at the DB level

---

### Relationships: a Foreign Key for Every Rule Path

Rules travel over relationships: `Rule.copy` and a formula reading `row.<parent>` need the child-to-parent relationship,
and `Rule.sum` / `Rule.count` need the parent-to-children one. `rebuild-from-database` generates those relationships from
the database's **foreign keys**. A database without them (common in legacy systems, where the application enforced them)
generates models with no relationships, and the build falls back to `session.query()` in events: code, not rules.

**Before writing any logic (Phase 1 of "implement reqs"),** for every requirement that copies from a parent, reads a
parent, or sums or counts children, find the relationship in `database/models.py`. If it is missing:

- **Default: add a real foreign key** to the database, then `rebuild-from-database`. Everything generated from the schema
  (models, API `include=`, Admin App, diagrams, ontology) then has it. Do this without asking: rules depend on it.
- **Only if the user said the schema is frozen**, or the parent side is a natural key with no evidence that it is
  unique: declare the relationship in `database/customize_models.py` instead (model only; see logic_bank_api.md,
  "Application-generated keys", item 2, for the form).

Evidence for a missing relationship, most reliable first: a modernization package's relationships table (its
requirements.md, section 1), ORM mappings in legacy code, joins in SQL and views, then the column names (`customer_id`
beside a `customer` table). Record each one you add as a 🟡 FYI in ad-libs.md, with its evidence.

**A natural key that the code treats as unique** (the parent side is not the primary key, eg a code or number): if
the legacy code shows it is unique, add a unique constraint on it and a real foreign key to it, and record it as a 🔴 item
in ad-libs.md for review. Evidence of uniqueness is a lookup that expects exactly one row and fails otherwise: `SELECT
... INTO` (raises TOO_MANY_ROWS), JPA `getSingleResult()`, a Spring Data `findBy...` returning one entity, SQLAlchemy
`.one()`, Django `.get()`. Not evidence: `.first()`, `LIMIT 1`, `ROWNUM = 1`, or a loop over the results (they tolerate
duplicates). Without that evidence, declare the relationship in `customize_models.py`.

The 🔴 item states the implications, which are not trivial:

- **Existing duplicates fail it.** Check first (`SELECT <key>, COUNT(*) ... GROUP BY <key> HAVING COUNT(*) > 1`); any
  rows found are a finding, and the constraint waits for a decision.
- **Other writers.** In production, a legacy program still writing the table is rejected when it inserts a duplicate
  the old code tolerated somewhere.
- **The scope of uniqueness.** Unique per tenant or company (`ad_client_id`), per period, or only among active rows means
  a composite or partial key, not the code alone. A case-insensitive lookup (`UPPER(code) = ...`) is not the same as a
  case-sensitive constraint. Nullable key columns allow several nulls.
- **Composite keys.** The foreign key then has every key column, on both sides.

SQLite: `CREATE UNIQUE INDEX` works on an existing table; the child's foreign key on an existing column still needs the
table-copy recipe below.

**SQLite cannot add a foreign key to an existing column** (`ALTER TABLE ... ADD COLUMN ... REFERENCES` works only for a new
column). Recreate the table, from the project directory, after copying the database:

```bash
cp database/db.sqlite database/db.sqlite.bak
sqlite3 database/db.sqlite ".schema orders"          # the CREATE TABLE and CREATE INDEX statements to copy
```
```sql
PRAGMA foreign_keys=OFF;
BEGIN;
CREATE TABLE orders_new (                            -- the CREATE TABLE above, unchanged, plus:
    ...,
    FOREIGN KEY (customer_id) REFERENCES customer (id)
);
INSERT INTO orders_new SELECT * FROM orders;         -- same columns, same order
DROP TABLE orders;
ALTER TABLE orders_new RENAME TO orders;
CREATE INDEX ix_orders_customer_id ON orders (customer_id);   -- and the table's other indexes, from .schema
COMMIT;
PRAGMA foreign_keys=ON;
PRAGMA foreign_key_check;                            -- must print nothing: orphan rows are a finding, not ignored
```

Then `genai-logic rebuild-from-database --db_url=sqlite:///database/db.sqlite`, and confirm the relationship appears in
`models.py`. Orphan rows (a child whose parent does not exist) are reported to the user, not deleted.

### Allocate Pattern: Junction Tables Must Be in the DDL

> **🔑 Allocate junction tables belong in schema design, not logic authoring.**
> Before writing any DDL, scan the domain spec for distribution/allocation phrases (see signal list below). If found, the DDL must include junction tables with the three-role pattern. Once `models.py` is generated from those tables, `Allocate` has rows to create into and `Rule.copy`/`Rule.formula` companion rules work naturally.
> **If you find yourself writing `Rule.copy` + `Rule.formula` to derive values on rows that don't exist yet, the Allocate scan was skipped** — add the junction table(s) via DDL + `rebuild-from-database`, then use `Allocate`.
>
> **🚨 ALLOCATE SCAN — verification before writing any DDL:**
> Scan the domain prompt for ANY of these phrases:
> - "distribute/allocate/split [amount/cost/charge] to [departments/accounts/recipients]"
> - "when a [charge/cost/payment] is received, distribute to..."
> - "each [dept/recipient] covers X% of the cost"
> - "charges flow to departments, then to GL accounts" ← signals CASCADE allocation
> - "allocate [payment/budget/bonus] to [orders/employees]"
> - "apply payment to invoices/orders [oldest/priority] first"
>
> **If ANY phrase matches → add junction tables to the DDL NOW:**

**The three-role pattern — always three tables:**

| Role | What it is | Key columns |
|------|-----------|-------------|
| **Provider** | The row being inserted that triggers allocation | `amount` (total to distribute) |
| **Recipient** | Existing rows that define how to split | `percent` or `amount_owed` |
| **Allocation** (junction) | Created by `Allocate` for each recipient | `amount` (derived), FK→Provider, FK→Recipient |

**Single-level example — Charge → Departments:**
```sql
-- Provider: charge (already exists)
-- Recipient: project_funding_line (already exists)
-- Junction — ADD THIS:
CREATE TABLE charge_dept_allocation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    charge_id INTEGER REFERENCES charge(id),
    project_funding_line_id INTEGER REFERENCES project_funding_line(id),
    department_id INTEGER,
    percent REAL,        -- derived by Rule.copy
    amount REAL          -- derived by Rule.formula
);
```

**Cascade example — Charge → Departments → GL Accounts (two junction tables):**
```sql
-- Level-1 junction (charge → dept):
CREATE TABLE charge_dept_allocation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    charge_id INTEGER REFERENCES charge(id),
    project_funding_line_id INTEGER REFERENCES project_funding_line(id),
    department_id INTEGER,
    percent REAL,
    amount REAL
);

-- Level-2 junction (dept allocation → GL account):
CREATE TABLE charge_gl_allocation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    charge_dept_allocation_id INTEGER REFERENCES charge_dept_allocation(id),
    dept_charge_definition_line_id INTEGER REFERENCES dept_charge_definition_line(id),
    gl_account_id INTEGER,
    percent REAL,
    amount REAL
);
```

**Signal → table count mapping:**

| Signal phrase | Junction tables needed |
|---|---|
| "distribute charges to departments" | 1 (charge → dept allocation) |
| "charges flow to departments, then to GL accounts" | 2 (cascade: + dept → GL allocation) |
| "allocate payment to orders, oldest first" | 1 (payment → payment allocation) |
| "budget allocated to depts, then each dept to its G/L" | 2 (cascade) |

**► Full Allocate reference:** `docs/context/allocate.md`

---

### Request Pattern: Schema Consequences Before Writing DDL

> **🔑 Request Pattern schema decisions belong in schema design, not logic authoring.**  
> Before writing any DDL, if the domain spec involves AI matching, external API calls, email, or Kafka messages — enumerate the `Sys*` table columns and any adjustments to the triggering table now. Once `models.py` is generated from the correct schema, all fields exist and the handler can populate them naturally.  
> **If you find missing audit columns or a NOT NULL FK that the handler needs to set post-insert, schema design was incomplete** — add the columns via DDL + `rebuild-from-database`.
>
> **🚨 REQUEST PATTERN SCAN — verification before writing any DDL:**  
> If step 3 of the workflow identified a Request Pattern, confirm ALL of the following before writing any `CREATE TABLE`:
>
> **`Sys*` request table — three column groups required:**  
> (Request tables only: integration side effects such as AI, email, Kafka. Other `sys_` tables (`sys_config`, state and
> transition tables, `sys_task_<process>` task tables) are not request tables and do not get these columns: see
> tasks_and_timers.md for task tables.)
>
> | Group | Columns | Notes |
> |---|---|---|
> | Input fields | What the caller provides | e.g. `contractor_id`, `project_description` |
> | Response fields | What the handler writes back | e.g. `matched_project_id`, `confidence`, `reason` |
> | **Audit fields** | **`request TEXT`** and **`created_on TEXT`** | Full AI prompt sent + ISO timestamp — always include both |
>
> **Triggering table adjustments:**  
> If the handler resolves a normally-required FK *after* the row is inserted (e.g. AI matches `project_id` from a free-text description), that FK **must be nullable** and a `*_description TEXT` input column must exist on the triggering table:
>
> ```sql
> -- ✅ CORRECT — project_id nullable so handler can set it after insert
> CREATE TABLE charge (
>     id                  INTEGER PRIMARY KEY AUTOINCREMENT,
>     project_id          INTEGER REFERENCES project(id),   -- nullable: AI fills this in
>     project_description TEXT,                              -- AI input field
>     contractor_id       INTEGER REFERENCES contractor(id),
>     amount              NUMERIC(15,2) NOT NULL,
>     ...
> );
> ```
> ```sql
> -- ❌ WRONG — NOT NULL blocks insert before handler runs
> project_id INTEGER NOT NULL REFERENCES project(id),
> -- ❌ WRONG — missing description means handler has nothing to match on
> ```
>
> **Checklist — must all be YES before writing DDL:**
> - [ ] `Sys*` table has `request TEXT` (AI prompt audit)
> - [ ] `Sys*` table has `created_on TEXT` (timestamp)
> - [ ] Every FK the handler sets post-insert is **nullable** on the triggering table
> - [ ] A `*_description TEXT` input column exists for each AI-matched FK

---

### SysConfig: Runtime-Configurable System Constants

`starter.sqlite` ships with a `sys_config` table containing one system row. Use it for **rates, thresholds, and dates that would otherwise be hardcoded Python constants** — so they can be changed at runtime without touching code.

> **� Constant extraction belongs in schema design, not logic authoring.**  
> Before writing any DDL, scan the domain spec for every rate, threshold, and regulatory date (e.g. `0.25`, `5000.0`, `'2025-12-26'`) and add each as a named `SysConfig` column. Once `models.py` is generated, those columns exist and the wiring steps below work naturally.  
> **If you find literals during logic writing, schema design was incomplete** — add the missing column via `ALTER TABLE sys_config ADD COLUMN ...` + `rebuild-from-database`, then replace the literal.
>
> **🚨 LITERAL SCAN — verification before finalising any logic file:**  
> Search every `Rule.formula` / `Rule.constraint` lambda for numeric or date literals.  
> Any literal that represents a **rate, threshold, or regulatory date** (e.g. `0.05`, `0.25`, `5000.0`, `'2025-12-26'`) **must not stay in the lambda** — it means the constant extraction step was skipped; fix the schema, then wire it.  
> Literals that are pure arithmetic constants (e.g. `100` in a percentage conversion) are fine to leave.

**❌ WRONG — hardcoded Python constants:**
```python
_SURTAX_RATE   = 0.25       # change requires code edit + redeploy
_LOW_VALUE_CAD = 5_000.0
_EFFECTIVE_DATE = "2025-07-31"
```

**✅ CORRECT — columns on `sys_config`, copied to transactional rows:**

**Step 1: Add domain columns to `SysConfig` in `models.py`:**
```python
class SysConfig(Base):
    __tablename__ = 'sys_config'
    id              = Column(Integer, primary_key=True, autoincrement=True)
    name            = Column(Text, server_default=text("'system'"))
    surtax_rate     = Column(Numeric(8, 6), server_default=text("0.25"))
    low_value_cad   = Column(Numeric(15, 2), server_default=text("5000.0"))
    effective_date  = Column(Text, server_default=text("'2025-07-31'"))
```

**Step 2: Add FK to the transactional header table + copy columns down:**
```python
class CustomsDeclaration(Base):
    sys_config_id   = Column(ForeignKey('sys_config.id'), server_default=text("1"))
    # Copied from SysConfig — LB owns the dependency
    surtax_rate     = Column(Numeric(8, 6))
    low_value_cad   = Column(Numeric(15, 2))
    effective_date  = Column(Text)

    sys_config : Mapped["SysConfig"] = relationship(back_populates="CustomsDeclarationList")
```

**Step 3: `Rule.copy` brings values down — LB tracks the dependency:**
```python
Rule.copy(derive=models.CustomsDeclaration.surtax_rate,
          from_parent=models.SysConfig.surtax_rate)
Rule.copy(derive=models.CustomsDeclaration.low_value_cad,
          from_parent=models.SysConfig.low_value_cad)
Rule.copy(derive=models.CustomsDeclaration.effective_date,
          from_parent=models.SysConfig.effective_date)
```

**Step 4: Entry-level formulas reference the declaration's copied values:**
```python
Rule.formula(derive=models.CustomsEntry.cn2528_surtax_amount,
    as_expression=lambda row: row.value_for_duty * row.declaration.surtax_rate
        if row.cn2528_applicable else Decimal(0))
```

**Why FK + Rule.copy — not a session query or module-level cache:**

| Approach | DB reads | LB tracking | Rate change propagates |
|---|---|---|---|
| `session.query(SysConfig)` in formula | 1/txn (session cache) | ❌ hidden from LB | ❌ requires app restart |
| Module-level cache | 1/app lifetime | ❌ hidden from LB | ❌ requires app restart |
| **FK + `Rule.copy`** | 1/txn (session cache) | ✅ LB sees dependency | ✅ updating `sys_config` row re-fires all affected rules |

The FK approach costs nothing in performance (SQLAlchemy session cache — one DB read per transaction regardless of how many rules access it) and gains full LB dependency tracking. If the surtax rate changes from 25% to 30%, update the `sys_config` row and every affected declaration recalculates automatically.

**Seeding:** The `alp_init.py` seed script should insert one `sys_config` row with current system values. The FK `server_default=text("1")` means new transactional rows auto-point to it — no user action required.

---

### Use DECIMAL/Numeric for Monetary and Rate Columns

Never use `Float` for money amounts or rates. `Float` uses IEEE 754 binary representation — it **cannot represent most decimal fractions exactly**, causing silent rounding drift that compounds across multi-row calculations. For financial and regulatory systems this is incorrect by definition.

Use SQLAlchemy `Numeric(precision, scale)` instead:

| Column type | Recommended type | Example |
|---|---|---|
| Monetary amounts | `Numeric(15, 2)` | `customs_value`, `duty_amount`, `total_tax` |
| Rates stored as fractions (0.25 = 25%) | `Numeric(8, 6)` | `surtax_rate = 0.250000`, `tax_rate = 0.130000` |
| Rates stored as percentages (25.0 = 25%) | `Numeric(7, 4)` | `surtax_rate = 25.0000`, `tax_rate = 13.0000` |

**✅ CORRECT:**
```python
from sqlalchemy import Numeric

class SurtaxLineItem(Base):
    customs_value   = Column(Numeric(15, 2), nullable=False)  # monetary amount
    duty_amount     = Column(Numeric(15, 2))                  # derived by rule
    surtax_amount   = Column(Numeric(15, 2))                  # derived by rule
    pst_hst_amount  = Column(Numeric(15, 2))                  # derived by rule

class HSCodeRate(Base):
    base_duty_rate  = Column(Numeric(8, 6))   # e.g. 0.050000 = 5%
    surtax_rate     = Column(Numeric(8, 6))   # e.g. 0.250000 = 25%
```

**❌ WRONG:**
```python
class SurtaxLineItem(Base):
    customs_value  = Column(Float)   # ← binary floating-point, not exact decimal
    duty_amount    = Column(Float)   # ← drift accumulates across line items
```

**In formulas** — normalize with `Decimal` to prevent mixed-type drift:
```python
from decimal import Decimal

# Safe: Decimal × Decimal
Rule.formula(derive=models.SurtaxLineItem.duty_amount,
    as_expression=lambda row: row.customs_value * row.hs_code_rate.base_duty_rate
        if row.customs_value and row.hs_code_rate else Decimal(0))
```

---

## Part 2: Business Logic Architecture

### The Golden Rule: Try HARD to Use Rules First

**Priority hierarchy:**
1. **Declarative rules** (formulas, sums, counts, constraints) - ALWAYS TRY FIRST
2. **Events** (before/after/commit events) - fallback when rules can't handle it

### Working Values: Use Model Columns, Not Helper Functions

**This is the most common AI mistake when implementing complex logic.**

When a formula requires intermediate calculations (proof acceptability, eligibility checks, conditional flags), the instinct is to write a helper function:

```python
# ❌ WRONG — helper function hides dependencies from LogicBank
def _steel_proof_acceptable(row) -> bool:
    if not row.com_proof_provided:
        return False
    proof = (row.com_proof_type or "").lower()
    return proof in {"mill_cert", "technical_cert"}

Rule.formula(derive=models.CustomsEntry.cn2528_applicable,
    as_expression=lambda row: _steel_proof_acceptable(row) and ...)
```

**Why this breaks:** LogicBank scans the expression body (lambda or `calling=` function) for `row.<attr>` references to build its dependency graph. The lambda above contains only `_steel_proof_acceptable(row)` — LB sees **zero dependencies**. When `row.com_proof_type` or `row.com_proof_provided` changes, LB does not know to re-fire this rule. The derived value silently stays stale.

**The fix: make every working value an actual model column + `Rule.formula`.**

```python
# ✅ CORRECT — each working value is a real Column + Rule.formula

# Step 1: Add columns to model
class CustomsEntry(Base):
    # ... input fields ...
    steel_proof_acceptable  = Column(Integer, server_default=text("0"))  # working value
    alum_proof_acceptable   = Column(Integer, server_default=text("0"))  # working value
    cn2528_pre_exempt       = Column(Integer, server_default=text("0"))  # working value
    cn2528_applicable       = Column(Integer, server_default=text("0"))  # final result
    cn2528_surtax_amount    = Column(Numeric(15, 2), server_default=text("0"))

# Step 2: Declare each working value as a Rule.formula
# LB scans each lambda, builds a proper dependency chain
Rule.formula(derive=models.CustomsEntry.steel_proof_acceptable,
    as_expression=lambda row: (
        1 if row.com_proof_provided and (row.com_proof_type or "").lower() in {"mill_cert", "technical_cert"}
        else 0
    ))

Rule.formula(derive=models.CustomsEntry.cn2528_pre_exempt,
    as_expression=lambda row: (
        1 if row.is_subject_steel and not row.steel_proof_acceptable  # ← LB sees this dependency
        else 0
    ))

Rule.formula(derive=models.CustomsEntry.cn2528_applicable,
    as_expression=lambda row: (
        1 if row.cn2528_pre_exempt                                     # ← LB sees this dependency
            and row.declaration.candidate_cn2528_value > 5000
        else 0
    ))

Rule.formula(derive=models.CustomsEntry.cn2528_surtax_amount,
    as_expression=lambda row: row.value_for_duty * Decimal("0.25")
        if row.cn2528_applicable else Decimal(0))
```

**Benefits:**
- ✅ LB tracks every dependency — rules re-fire correctly on any input change
- ✅ Working values are inspectable on the row (visible in Admin UI, API, tests)
- ✅ Each step is independently testable
- ✅ Dependency chain is explicit and auditable

**Rule of thumb:** If you feel like writing a helper function called from a rule expression, that function's return value should instead be a model `Column` derived by its own `Rule.formula`.

---

### Calculations Belong in Formulas, Not Events

**✅ CORRECT - Use Formulas:**
```python
# Simple calculations
Rule.formula(derive=models.CustomsEntry.base_duty_amount,
             as_expression=lambda row: 
                (row.customs_value or Decimal(0)) * 
                (row.base_duty_rate or Decimal(0)) / Decimal(100))

# Complex conditional logic (HST vs GST+PST)
Rule.formula(derive=models.CustomsEntry.gst_amount,
             as_expression=lambda row: 
                (row.duty_paid_value or Decimal(0)) * 
                ((row.province.hst_rate if row.province and row.province.hst_rate else 
                  row.province.gst_rate if row.province else Decimal(0)) / Decimal(100)))

Rule.formula(derive=models.CustomsEntry.pst_amount,
             as_expression=lambda row: 
                Decimal(0) if (row.province and row.province.hst_rate) else
                (row.duty_paid_value or Decimal(0)) * 
                ((row.province.pst_rate if row.province else Decimal(0)) / Decimal(100)))

# Dependent calculations (engine handles ordering automatically)
Rule.formula(derive=models.CustomsEntry.total_duty_tax,
             as_expression=lambda row: 
                (row.base_duty_amount or Decimal(0)) + 
                (row.surtax_amount or Decimal(0)) + 
                (row.gst_amount or Decimal(0)) + 
                (row.pst_amount or Decimal(0)))
```

**❌ WRONG - Procedural Code in Events:**
```python
# DON'T DO THIS - Calculations in row_event
def calculate_taxes(row: models.CustomsEntry, old_row, logic_row):
    province = logic_row.session.query(models.Province)...
    
    if province.hst_rate and province.hst_rate > 0:
        row.gst_amount = row.duty_paid_value * province.hst_rate / Decimal(100)
        row.pst_amount = Decimal(0)
    else:
        row.gst_amount = row.duty_paid_value * province.gst_rate / Decimal(100)
        row.pst_amount = row.duty_paid_value * province.pst_rate / Decimal(100)

Rule.row_event(on_class=models.CustomsEntry, calling=calculate_taxes)
```

**Why formulas are better:**
- ✅ **Automatic ordering** - Engine determines execution sequence based on dependencies
- ✅ **All change paths work** - If `duty_paid_value` changes, `gst_amount` recalculates automatically
- ✅ **No ordering bugs** - Can't get the sequence wrong
- ✅ **Declarative** - Shows WHAT not HOW
- ❌ **Events require manual ordering** - early_row_event → row_event → commit_row_event
- ❌ **Easy to miss change paths** - Formula dependencies not obvious in procedural code

### When to Use Events (Fallback Cases)

Events are appropriate for:

**✅ Valid Event Uses:**

1. **Audit Trail Creation** (side effect, not calculation): recording changes to existing data is its own pattern -
   see PATTERN 3c "Recording Changes (Auditing)" in `logic_bank_patterns.md` (`RuleExtension.copy_row`, or a
   `commit_row_event` that inserts the audit row with old and new values, who and when). Do NOT create a `Sys*Req` table
   and `session.add` it from an `early_row_event` for this: nobody inserts a request when a value is edited.

2. **External Integrations** (Kafka, webhooks, email):
```python
def send_kafka_message(row: models.Order, old_row, logic_row):
    if row.date_shipped and not old_row.date_shipped:
        kafka_producer.send('order_shipping', row)

Rule.commit_row_event(on_class=models.Order, calling=send_kafka_message)
```

> **Kafka Ingest (EAI) — use a 2-message design.** When *consuming* from Kafka (not just publishing), resist the temptation to save the raw payload and parse it in a single transaction. A failed parse mid-flush **poisons the SQLAlchemy session** — you cannot commit the blob after an exception in the same session. Instead: (1) consumer saves the raw XML/JSON blob to a `ShipmentXml`-style row and commits; (2) a `row_event` on that insert publishes to a second topic; (3) a second consumer parses and persists in its own transaction. Kafka becomes the durable commit boundary — the blob is always saved, and parse failures are fully isolated.

3. **Lookups That Set Values** (early_row_event pattern):
```python
def lookup_surtax_rate(row: models.CustomsEntry, old_row, logic_row):
    """Lookup and SET surtax_rate - formulas will use it"""
    if row.ship_date >= surtax_effective_date:
        rate_obj = logic_row.session.query(models.SurtaxRate)...
        row.surtax_rate = rate_obj.surtax_rate if rate_obj else Decimal(0)

Rule.early_row_event(on_class=models.CustomsEntry, calling=lookup_surtax_rate)
```

**Key distinction:** Event *sets* the rate, formula *uses* the rate to calculate amounts.

### Fire-and-Forget Events vs. Request Pattern — Choosing the Right Tool

Both are implemented as event handlers on insert, but they serve different purposes:

| Aspect | Fire-and-Forget Event | Request Pattern |
|---|---|---|
| **Event type** | `commit_row_event` | `early_row_event` |
| **Response fields** | None — no output written back | Row has output fields (`status`, `result_id`, etc.) populated by the handler |
| **Caller gets result** | No — fire and forget | Yes — caller inserts request row, then reads response fields back |
| **Use case** | Side effect: send email, push to Kafka, write to log | Integration service with return value: AI selection, external API call, duty calculation |
| **Example** | `SysEmail` insert → `commit_row_event` sends email | `SysSupplierReq` insert → `early_row_event` calls AI, writes `chosen_supplier_id` back |

**Quick rule:**
- Caller doesn't need a result back? → **fire-and-forget** `commit_row_event`
- Caller needs a result (status, ID, calculated value)? → **Request Pattern** `early_row_event` with response fields

---

## Part 3: Complex Inserts - Request Pattern vs Custom API

### The Anti-Pattern: Custom API Service

**❌ WRONG - duty_calculator_service.py:**
```python
# api/api_discovery/duty_calculator_service.py
@jsonapi_rpc(http_methods=["POST"])
def calculate_duty(self, *args, **kwargs):
    """Custom API that does lookups, validation, calculation, then insert"""
    request_data = request.json["meta"]["args"]["data"]
    
    # Lookup HS code
    hs_code = session.query(HsCode).filter(...)...
    
    # Lookup surtax rate
    surtax_rate = session.query(SurtaxRate).filter(...)...
    
    # Validate
    if not hs_code:
        return {"error": "Invalid HS code"}
    
    # Calculate
    base_duty = value * base_rate / 100
    surtax = value * surtax_rate / 100
    
    # Create entry
    entry = CustomsEntry(
        hs_code_id=hs_code.id,
        base_duty_amount=base_duty,
        surtax_amount=surtax,
        ...
    )
    session.add(entry)
    return {"entry_id": entry.id}
```

**Problems:**
- 🔴 Business logic in API service (bypasses rules engine)
- 🔴 No audit trail of request vs result
- 🔴 Custom boilerplate (error handling, docs, testing)
- 🔴 Can't test logic independently
- 🔴 Multiple entry points need duplication

### The Correct Pattern: Request Object

**✅ CORRECT - Request Pattern:**

**Step 1: Create Request Table:**
```python
class SysCustomsReq(Base):
    """Request table for customs duty calculations"""
    __tablename__ = 'sys_customs_req'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # REQUEST FIELDS (user provides)
    hs_code_id = Column(ForeignKey('hs_code.id'), nullable=False)
    country_id = Column(ForeignKey('country.id'), nullable=False)
    province_id = Column(ForeignKey('province.id'), nullable=False)
    customs_value = Column(DECIMAL, nullable=False)
    ship_date = Column(Date, nullable=False)
    
    # RESPONSE FIELDS (system populates)
    customs_entry_id = Column(ForeignKey('customs_entry.id'))
    base_duty_amount = Column(DECIMAL)
    surtax_amount = Column(DECIMAL)
    total_duty_tax = Column(DECIMAL)
    calculation_status = Column(String)  # 'success', 'error'
    error_message = Column(String)
    
    # Relationships
    customs_entry = relationship("CustomsEntry")
```

**Step 2: Logic in early_row_event:**
```python
def process_customs_request(row: models.SysCustomsReq, old_row, logic_row):
    """All business logic here - validates, calculates, creates entry"""
    try:
        # Create actual entry (rules handle calculations automatically)
        entry = models.CustomsEntry(
            hs_code_id=row.hs_code_id,
            country_id=row.country_id,
            province_id=row.province_id,
            customs_value=row.customs_value,
            ship_date=row.ship_date
        )
        logic_row.session.add(entry)
        logic_row.session.flush()  # Get ID
        
        # Populate response fields (audit trail)
        row.customs_entry_id = entry.id
        row.base_duty_amount = entry.base_duty_amount
        row.surtax_amount = entry.surtax_amount
        row.total_duty_tax = entry.total_duty_tax
        row.calculation_status = 'success'
        
    except Exception as e:
        row.calculation_status = 'error'
        row.error_message = str(e)

Rule.early_row_event(on_class=models.SysCustomsReq, calling=process_customs_request)
```

**Step 3: Optional - API Wrapper (thin):**
```python
# Optional: If you want friendly API name
@jsonapi_rpc(http_methods=["POST"])
def CalculateDuty(self, *args, **kwargs):
    """Thin wrapper - just creates request"""
    request_data = request.json["meta"]["args"]["data"]
    
    req = models.SysCustomsReq(**request_data)
    session.add(req)
    session.flush()  # Triggers early_row_event with all logic
    
    return {
        "request_id": req.id,
        "entry_id": req.customs_entry_id,
        "total": float(req.total_duty_tax),
        "status": req.calculation_status
    }
```

**Benefits:**
- ✅ All logic in rules engine (governed, tested, maintained)
- ✅ Automatic audit trail (SysCustomsReq persists)
- ✅ Works from ANY entry point (API, Admin UI, batch, tests)
- ✅ Testable independently
- ✅ Single source of truth

---

## Part 4: Common Mistakes from Customs Example

### Mistake #1: Missing autoincrement

```python
# ❌ WRONG
id = Column(Integer, primary_key=True)

# ✅ CORRECT  
id = Column(Integer, primary_key=True, autoincrement=True)
```

### Mistake #2: Calculations in Events

```python
# ❌ WRONG - Procedural tax calculation in event
def calculate_taxes(row, old_row, logic_row):
    province = session.query(Province)...
    row.gst_amount = row.duty_paid_value * province.gst_rate / 100
    row.pst_amount = row.duty_paid_value * province.pst_rate / 100

# ✅ CORRECT - Declarative formulas
Rule.formula(derive=models.CustomsEntry.gst_amount,
             as_expression=lambda row: (row.duty_paid_value or 0) * 
                ((row.province.gst_rate or 0) / 100))
```

### Mistake #3: Custom API Instead of Request Pattern

```python
# ❌ WRONG - Business logic in custom API
@jsonapi_rpc(http_methods=["POST"])
def CalculateDuty():
    # 50+ lines of lookups, validation, calculation
    # No audit trail, hard to test, bypasses rules

# ✅ CORRECT - Request Pattern
# SysCustomsReq table + early_row_event
# Logic governed by rules engine, automatic audit
```

### Mistake #4: Unnecessary rebuild-from-database (and venv search)

**Context:** You're adding logic to a newly-created project that includes a Request table (e.g., `SysSupplierReq`).

**❌ WRONG - Assume model is missing, search for venv:**
```
# AI looks for venv, tries to activate it...
# AI runs: genai-logic rebuild-from-database
# ...all unnecessary overhead
```

**✅ CORRECT - Check models.py first:**
```bash
grep -n 'class SysSupplierReq' database/models.py
# → line 160: class SysSupplierReq(Base):
# Model already exists — no rebuild needed
```

**Why this happens:**
- `genai-logic create` already introspects the **full database** and generates all models
- If `sys_supplier_req` was in the database at creation time, `SysSupplierReq` is already in `models.py`
- `rebuild-from-database` is only needed when you add NEW tables/columns **after** the project was created

**Key rule:** Writing logic files (`.py` files in `logic/logic_discovery/`) is **pure file editing** — no venv activation required. Only CLI commands (`genai-logic rebuild-from-database`, running the server) need the venv.

**Decision tree:**
1. Need to write/edit a logic file? → Just edit the file. No venv needed.
2. New table added to DB after project creation? → `rebuild-from-database` (needs venv).
3. Model class already in `models.py`? → Skip rebuild entirely.

---

## Part 5: Seed Data

### Canonical Approach — `alp_init.py` (Flask context + LogicBank active)

The framework ships `database/test_data/alp_init.py`. This is the correct seed pattern for AI-generated projects: runs with Flask app context so LogicBank rules fire on insert — all computed columns populated correctly, no duplicated calculation logic.

It already has the required path fix at line 4:
```python
sys.path.insert(0, str(Path(__file__).parent.parent.parent))  # ensure project root on path
```

**Run from project root:**
```bash
cd /path/to/your_project
PROJECT_DIR=$(pwd) python database/test_data/alp_init.py
# Then open the Admin App at http://localhost:5656/
```

The framework also ships `database/test_data/test_data_preamble.py` which uses `TestBase + LogicBank.activate()` (no Flask) — a valid alternative, but it writes to `database/test_data/db.sqlite` (test copy), not the live `database/db.sqlite`. Change `db_url` if using for live seeding.

> **Note:** the `als genai-utils --rebuild-test-data` command (WebGenAI projects only) was retired with the other `genai-*` commands. Seed with `database/test_data/alp_init.py`.

### How It Works — The Two-Step Mechanism

`models.py` already has a conditional base class switch used by `test_data_preamble.py`:
```python
if os.getenv('APILOGICPROJECT_NO_FLASK') is None:
    Base = SAFRSBaseX   # requires Flask + SAFRS
else:
    Base = TestBase     # plain declarative_base() — no Flask needed
```

`test_data_preamble.py` activates LogicBank explicitly after creating the session:
```python
os.environ["APILOGICPROJECT_NO_FLASK"] = "1"  # Step 1: swap to TestBase
# ... create engine, session ...
LogicBank.activate(session=session, activator=declare_logic.declare_logic)  # Step 2: rules active
```

**Both steps are required.** The common failure is setting step 1 without step 2:
```python
os.environ["APILOGICPROJECT_NO_FLASK"] = "1"  # ← TestBase active
# LogicBank.activate() never called  ← rules SILENT
session.add(entry)  # all computed fields remain 0
```

`alp_init.py` uses the Flask context instead — equivalent result, different mechanism.

### Common Failures

| Error | Root cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'config'` | Project root not on `sys.path` | Ensure `sys.path.insert(0, str(Path(__file__).parent.parent.parent))` is the first lines — `alp_init.py` already has this |
| `ALSError: Sorry, row altered by another user` while seeding | The seed changes a row twice (an action after its insert), and optimistic locking compares versions | `alp_init.py` sets `OPT_LOCKING=ignored` for itself (Dec 2026): a seed is our own code. An older `alp_init.py`: run it with `OPT_LOCKING=ignored` |
| `Can't flag attribute '<state>' modified; it's not present in the object state` when a seed sets an action | The row was committed, so it is expired; the action attribute's setter flags the state column before it is loaded | The setter loads the column first (`getattr(self, state_column)`), as in logic_bank_api.md (Dec 2026); fix an older customize_models.py the same way |
| All computed fields are 0 | `APILOGICPROJECT_NO_FLASK=1` set but `LogicBank.activate()` never called | Add `LogicBank.activate(session=session, activator=declare_logic.declare_logic)` after session creation |
| Seed amounts drift from actual rules | Pre-computed values in raw sqlite3 script not updated when rules change | Use `alp_init.py` pattern instead — rules compute the values |
| A seed's update to a committed row runs, but rules that depend on the change do nothing (for example, setting `date_shipped` leaves the customer's balance as it was) | After a commit the object is expired; setting an attribute without reading it first gives the rules an `old_row` that already holds the new value, so they see no change | Read the attribute before setting it: `_ = order.date_shipped` then `order.date_shipped = ...` (Dec 2026, level 1 diagnostic) |
| Every update in the seed raises `ALSError` (optimistic locking) | A script sends no client checksum | Set `os.environ["OPT_LOCKING"] = "ignored"` at the top of the seed script, for its own run only |
| An update saves, but a `where=` count or sum on that column is not adjusted (no error) | The row was expired by an earlier `commit()`, and was updated without being read: LogicBank gets no old value, so it cannot see the change | Read the row before changing it after a commit (`session.refresh(row)`, or read any attribute first). REAL CASE (demo_eai, Dec 2026): a seed set `is_processed = True` after a commit and the daily processed counts stayed 0 |
| Shell heredoc garbled (`cmdand heredoc>`) | Terminal tool mangles multi-line heredocs | Write a `.py` file with `create_file`, then run `python script.py` — never `sqlite3 db << 'SQL'` |

---

## Part 6: Domain Automation Log

### Create a `docs/domain_automations/` file for every subsystem

After completing a subsystem (logic working, seed data loaded), create a log file in `docs/domain_automations/`. This folder records **what was automated, when, and from what prompt** — so you can reproduce or extend any subsystem later.

**Folder:** `docs/domain_automations/`

**File name:** snake_case name of the use case, e.g. `cbsa_steel_surtax.md`, `check_credit.md`, `freight_estimate.md`.

**Required contents:**

```markdown
# <Use Case Title>

**Created:** <ISO date, e.g. 2026-03-07>
**Tables:** <comma-separated list of tables created/modified>
**Rules:** <count and types, e.g. "18 rules: 4 copy, 7 formula, 5 sum, 2 constraint">

## Prompt

<exact prompt used to generate this subsystem — paste verbatim>

## Notes

<optional: design decisions, deviations from prompt, known gaps>
```

**Why:**
- Multiple subsystems accumulate in a project; the log makes each one reproducible
- The prompt is the spec — capturing it prevents "what did we ask for?" questions later
- Rule counts provide a quick sanity check if the subsystem is regenerated or extended
- `docs/domain_automations/` is a natural place for a human or AI to discover what automations exist in the project

**Example** — `docs/domain_automations/cbsa_steel_surtax.md`:

```markdown
# CBSA Steel Derivative Goods Surtax

**Created:** 2026-03-07
**Tables:** HsCodeRate, CountryOrigin, Province, SysConfig, CustomsEntry, SurtaxLineItem
**Rules:** 18 rules: 4 copy, 7 formula, 5 sum, 2 constraint

## Prompt

Create a fully functional application and database
 for CBSA Steel Derivative Goods Surtax Order PC Number: 2025-0917
 on 2025-12-11 and annexed Steel Derivative Goods Surtax Order
 under subsection 53(2) and paragraph 79(a) of the
 Customs Tariff program code 25267A to calculate duties and taxes
 including provincial sales tax or HST where applicable when
 hs codes, country of origin, customs value, and province code and ship date >= '2025-12-26'
 and create runnable ui with examples from Germany, US, Japan and China
 Transactions are received as a CustomsEntry with multiple
 SurtaxLineItems, one per imported product HS code.

## Notes

- CountryOrigin.surtax_rate is a DECIMAL multiplier (0.0=exempt, 0.25=full) — supports fractional rates
- Province uses single pre-combined tax_rate column (no gst/pst/hst split)
- SysConfig carries effective_date and program_code; copied to CustomsEntry header via Rule.copy
- CETA/CPTPP exemptions: Germany and Japan correctly modelled as surtax_rate=0.0
```

---

## Quick Reference

**When creating subsystems with multiple tables and business logic:**

0. **Spec = Floor, Not Ceiling:**
   - Prompt column lists are the *minimum anchor* — flesh out with domain-standard fields
   - Domain-floor constraints (`quantity > 0`, `unit_price`/`unit_value > 0`): not added silently; listed as 🔴 in ad-libs.md (see rule 8)
   - Always add `Rule.sum` for every numeric child column that rolls up to a header
   - Domain expert omissions = "obvious to them" — not "excluded"

1. **Data Models:**
   - `autoincrement=True` on all primary keys
   - Create columns for derived values
   - Singular capitalized class names
   - **Lookup tables for rates, schedules, classifications** — seed with known values; transactional rows reference via FK
   - **`sys_config` for system constants** (rates, thresholds, dates) — FK + `Rule.copy` to transactional header; never hardcode as Python constants
   - Lookup references: FK integers (`hs_code_id FK → HsCodeSchedule.id`), not string codes or boolean flags
   - Monetary amounts: `Numeric(15, 2)` — never `Float` (binary drift in financial calculations)
   - Rates as fractions: `Numeric(8, 6)`; rates as percentages: `Numeric(7, 4)`

2. **Business Logic:**
   - Working values = model columns + `Rule.formula` — never helper functions called from rule expressions
   - Try HARD to use formulas first
   - Events only for: audit, integration, lookups that set values
   - Calculations in formulas, not events (even complex conditionals)

3. **Complex Inserts:**
   - Direct domain insert — LogicBank rules derive everything
   - NOT `Sys*` wrapper tables (Request Pattern = integration side-effects only). A `sys_task_<process>` task table is
     different: it is the work item of an approval or review (the Task pattern, tasks_and_timers.md), created by a rule
     when its subject reaches a state, not a wrapper around the insert
   - NOT custom API services with embedded logic

4. **Seed Data + Admin App:**
   - Use `alp_init.py` with path fix — Flask + LogicBank active → correct computed values
   - Never shell heredocs — write a `.py` file with `create_file`, then run it
   - `APILOGICPROJECT_NO_FLASK=1` = LogicBank suppressed = zero computed fields
   - After seeding, open Admin App at `http://localhost:5656/` — this IS the runnable UI

5. **Ask for detailed guidance:**
   - "Should I read subsystem creation guidelines?"
   - When uncertain, consult before implementing

6. **Domain Automation Log:**
   - After completing a subsystem, create `docs/domain_automations/<use_case_name>.md`
   - Include: created date, tables, rule counts, and the verbatim prompt
   - Multiple subsystems → multiple files; the folder is the project's automation index

7. **Executable Requirements Ad-Lib Report:**
   - If running an 'implement reqs' workflow, you MUST create the `docs/requirements/<name>/ad-libs.md` report and Diagnostic Appendix. Do NOT skip this.

   **⛔ PLANNING GATE — two mandatory phases before writing a single line of code:**

   This is the discipline that separates correct implementations from broken ones.
   Gemini skips this and discovers missing columns mid-implementation, causing error loops.
   Claude does this naturally — read everything, assess globally, then code with full knowledge.

   ---

   **Phase 1 — Schema Impact Assessment**

   Files read in this phase (in order):
   ```
   1. docs/requirements/<name>/requirements.md        — ALL steps, completely
   2. docs/requirements/<name>/message_formats/*      — every sample file
   3. database/models.py                              — current columns on every affected table
   ```

   Assess across ALL steps simultaneously — do not assess one step at a time:
   - EAI / Kafka consume present (any step)? → blob table needed
   - Rule.sum or Rule.count needed (any step)? → derived columns needed on parent table
   - row_event side-effects (matching, enrichment)? → note pattern, no schema change
   - Request Pattern (a value chosen by AI, or an email / Kafka message / external call whose result the rules use)?
     → a `Sys*Req` table is needed: input columns, result columns, audit columns `request TEXT` and `created_on TEXT`,
     parent FKs nullable (see `.github/copilot-instructions.md`, System Creation Services step 4c). Put it on the DDL
     change list now; create it with SQL DDL + rebuild-from-database, never by editing models.py by hand.
   - Any requirement references a column not yet in models.py? → add it now
   - Per-day / per-month totals (an operations or flow dashboard)? → a totals table (`daily_flow`, PK `day` TEXT) plus
     `CreatedOn` and `CreatedOnDay` columns (FK to it) on each counted table, and stamping turned on — see
     `queries_dashboards.md`, "Per-period totals". Add them to the DDL list now.
   - "Record each request, with its outcome" on a custom API? → an `<Api>Request` table (project CE, B2B API section,
     "Opt-in: record each request"). Not without that clause.
   - Does the requirement describe something already represented by an existing
     table (e.g. "past due letters" → `SysEmail`, "current rates" → `SysConfig`)?
     → reuse that table (add a column to it if needed, e.g. `SysEmail.resolved`)
     instead of inventing a new standalone column. Scan `models.py` for existing
     `Sys*`/infrastructure tables before designing new ones.

   **🚨 Per-clause FK inventory — a multi-condition Scenario hides one lookup per clause:**
   A Gherkin `Scenario` with several `Given`/`And` lines is not one signal to check once —
   it is N separate signals, one per line. Walk every `Given`/`And` clause individually and
   ask "does this clause name a lookup entity?" — do not stop after the first or
   most-obviously-phrased lookup clause and assume the rest are plain conditions.

   Lookup-entity phrasing is not limited to "lookup using..." — these all name the same
   pattern (a transactional row classified by membership in some reference table):
   - "...using first ten digits of the harmonized tariff number" (explicit "lookup")
   - "...released at a CBSA-**designated** customs office" (adjective + named entity = lookup, no FK column exists yet)
   - "...by an **authorized** CLVS courier" (adjective + role = may be a lookup OR a fixed code list — check if a table already models it)

   For each clause that names a lookup entity, confirm there is (or add) an integer FK column
   on the transactional table pointing at that lookup's table — same check as the FK inventory
   table below, just applied per-clause instead of once per requirement.

   **If the database already exists** (rebuild-from-existing-db, not System Creation Services
   from scratch), also check whether the lookup table is already present and seeded —
   `grep` `models.py` and the live schema for a plausible table name before concluding "needs
   new schema." A lookup table can be fully populated with real data and still have **zero**
   transactional tables pointing an FK at it — its presence is not evidence the FK was wired.

   **Real failure case:** A 5-condition CLVS eligibility Scenario had Check 4 ("lookup using
   first ten digits...") correctly given an FK (`controlled_regulated_goods_id`), while Check 5
   ("released at a CBSA-designated customs office") was implemented as a comment-only
   placeholder — even though the `customs_office` lookup table existed in the database with
   104 seeded rows, and `clvs_release` was the exact flag the clause needed. The FK inventory
   ran once, against the most obviously-phrased clause, and never revisited the others.

   **🚨 Catching the clause is not the same as wiring it correctly — the FK is still the
   default, even when a snapshot value is what the rule actually needs.** A second
   implementation of the same Check 5 clause *did* catch the lookup (per-clause scan
   worked), but then added a denormalized snapshot column (`Shipment.clvs_release`,
   populated via `early_row_event` querying `CustomsOffice` and copying the flag) instead
   of the integer FK (`customs_office_id`) — reasoning that the eligibility flag shouldn't
   retroactively change if the office's CLVS status changes later. That snapshot-vs-live
   reasoning is legitimate (see the Rule.copy-vs-Rule.formula guidance in
   `logic_bank_api.md`), but it answers the wrong question: snapshot-vs-live is about how
   the *value* propagates, not about whether the *FK* exists. Skipping the FK gives up the
   navigable relationship to `CustomsOffice` (which office was this? — no longer
   answerable from `Shipment` alone) for no benefit, since the FK and the snapshot column
   can coexist. **Add the FK regardless of which snapshot/live choice you make for the
   value.** If there is a genuine reason to skip the FK, that is an ad-lib — write it in
   `ad-libs.md` explicitly, do not just add the snapshot column silently.

   **Produce one complete DDL change list covering ALL steps.**
   Run DDL + `rebuild-from-database` ONCE before writing any logic or mapper files.
   ❌ NEVER discover a missing column while writing a logic file — that causes an error loop.

   **🚨 Traceability anchor for rule-less requirements:** a requirement implemented by a
   custom API, Kafka handler/mapper or security grants (no `logic/logic_discovery/` file) must
   carry its `Feature: <name>` line, verbatim from requirements.md, in the module docstring of
   the file that implements it — otherwise the Requirements Traceability Report shows it as
   "not implemented". Write it when you write the file; adding it later edits source after the
   test run and forces a re-run. Scanned globs and format: see STEP 6 in
   `.github/copilot-instructions.md` ("NON-LOGIC IMPLEMENTATION FILES").

   **🚨 MANDATORY CLOSING CHECK — "planned a derived column" is not the same as "derived it":**
   Every row in the DDL change list whose Reason names a rule type (e.g. "Rule.count where=
   clause", "Rule.formula output") is a promise that some code will assign that column —
   not just declare a rule that reads it. Before the report is complete (after coding, not
   during Phase 1 planning), go back through this same DDL change list and confirm, for each
   such row, that the logic file actually contains an assignment to that column
   (`row.<col> = ...` in an `early_row_event`/`row_event`, or a `Rule.formula`/`Rule.copy`
   whose `derive=` names it). A column that only ever appears on the *reading* side (inside
   a `Rule.count`/`Rule.sum` `where=`, or a `_reasons()`-style helper) and never on the
   *writing* side is a bug, not a finding to note — fix it before finishing, don't just log it.

   **Real failure case (customs_demo_clvs, Aug 2026):** the DDL change list correctly
   included `shipment_commodity | ADD is_prohibited | Step 3 — Rule.count where= clause` —
   the AI had already reasoned, correctly, that this column existed because a rule would
   read it. The Phase 2 anti-pattern checklist even explicitly named it, paired with its
   sibling column, as confirmed-correct: "`is_prohibited`/`controlled_regulated_goods_id`
   are child-table Rule.count sources, not a stale parent flag." Despite writing this down
   twice, the actual logic file only ever wrote `controlled_regulated_goods_id` (via a real
   HS-code lookup) — `is_prohibited` was never assigned anywhere, so the `Rule.count` reading
   it was permanently stuck at 0. The gap was 3 missing lines in an early_row_event that
   otherwise correctly set the sibling column right next to it. This is not a case of the AI
   not knowing a derivation was needed — its own planning notes proved it knew. It planned
   correctly and then didn't close the loop on its own plan. This closing check exists
   because the DDL change list already contains everything needed to catch this — it's a
   verification against the AI's own prior reasoning, not new analysis.

   ---

   **Phase 2 — CE / Pattern Assessment**

   Files read in this phase (in order):
   ```
   1. docs/context/eai_subscribe.md                 — if EAI detected in Phase 1
   2. docs/context/logic_bank_api.md                — rule type selection
   3. docs/context/logic_bank_patterns.md           — anti-patterns, calling= wiring
   ```

   For each requirement step, identify:
   - Rule types needed: sum / count / formula / row_event / after_flush_row_event
   - Which CE anti-patterns apply (parent flag vs child count, as_expression vs calling=, etc.)
   - EAI: confirm 2-message design, all 8 artifacts, named dict return from mapper

   ---

   **Write the Pre-Coding Analysis to ad-libs.md NOW** (before any code).
   The format is in the Diagnostic Appendix section below — fill in Phase 1 and Phase 2 findings.

   **⚠️ EXACT OUTPUT FORMAT — do not invent your own structure.**
   Write `docs/requirements/<name>/ad-libs.md` using this template verbatim.
   Fill in the Pre-Coding Analysis BEFORE coding. Complete the rest at the end.
   Every section heading, every table column, every placeholder must appear exactly as shown.

   Severity tiers:
   - 🔴 **Review required** — AI guessed something the spec didn't cover. Dev MUST verify.
   - 🟡 **FYI** — standard pattern applied. Almost certainly correct; no action needed.
   - A term the spec uses but never defines, which you had to interpret (e.g. "unpaid" orders), is 🔴, even when
     one reading is the obvious convention. 🟡 is only for standard patterns that involved no interpretation.

   ---
   *(begin template — copy everything below this line into the file)*

   ## Ad-Libs Report
   **N items need your review. M FYIs — standard patterns, no action needed.**

   ---

   ## Walkthrough

   Five steps, one or two lines each — what actually happened, in order. This is the
   scannable summary; full diagnostic detail (DDL list, rule plan, rejected alternatives,
   replay log) is collapsed below, not repeated here.

   1. **Basic data model** — [entities/tables inferred from the spec]
   2. **Derived/predicted schema additions** — [constants found → SysConfig; FK/lookup
      columns added; allocate junction tables detected (or "none"); Request Pattern
      columns added (or "none")]
   3. **Create db** — [DDL + rebuild-from-database — table count]
   4. **Run impl-req** — [rule types used: sum/count/formula/constraint/Allocate/events]
   5. **Test data / testing** — [alp_init.py seed status; Behave tests if created]

   <details markdown>
   <summary>Full diagnostic detail (DDL change list, rule plan, rejected alternatives, replay log)</summary>

   ### 🟢 Diagnostic Appendix

   #### Pre-Coding Analysis
   *(written before any code — both phases completed in order)*

   **Phase 1 — Schema Impact Assessment**
   Files read: `requirements.md` (all steps), `message_formats/*` (all files), `database/models.py`

   | Step | Signal |
   |---|---|
   | Step 1 — [title] | [EAI detected / Rule.sum needed / Rule.count needed / Rule.row_event / Request Pattern (Sys*Req table) / no schema change] |
   | Step 2 — [title] | [signal] |

   DDL change list *(one row per change — covers ALL steps, run once before any coding)*:

   | Table | Change | Reason |
   |---|---|---|
   | [table] | ADD COLUMN [col] [type] | Step N — [rule type] |
   | [table] | CREATE TABLE [name] | Step N — EAI blob table |
   | [sys_x_req] | CREATE TABLE [name] | Step N — Request Pattern audit table |

   *If no DDL needed: "None — all required columns already present in models.py"*

   Patterns recognized *(from `logic_patterns.md`; only patterns the requirement did NOT name)*:

   | Step | Phrase that matched | Pattern → construct | |
   |---|---|---|---|
   | Step N — [title] | "[the requirement's words]" | [States → Rule.state + sys_<col>_state / sys_<col>_transition tables] | 🟡 clear / 🔴 judgment call: [alternative rejected] |

   *If none: "None — every pattern used was named in the requirements"*

   Why not rules *(one row per requirement built with no Rule.*: only services, functions or events)*:

   | Requirement | What was built | Rule considered | Why it cannot express it |
   |---|---|---|---|
   | [R4 / IID-05 — title] | [`file.py:line` `function`, one per thing built, eg `order_events.py:42` `post_activity`] | [constraint / sum / formula / copy / state] | [eg an external call, a message, a schedule] |

   *"What was built" starts each item with its `file:line` (the def line), like the Review Required table: a reviewer
   must be able to click to the code. A function or event name alone is not enough, nor "request mapping in the API".*

   *"No relationship", "no column" or "the schema has no foreign keys" is not a reason: add it in Phase 1 and write the
   rule. Nor are these:*

   | Reason given | Why it is not one |
   |---|---|
   | "It settles later in the transaction" (counts change during row logic) | Ordering is the engine's job: a formula re-derives when what it reads changes. |
   | "It inserts rows" (an activity, a notice, a log entry) | Posting: the event inserts only its own values; formulas on the target table derive the rest (logic_bank_patterns.md PATTERN 3c). |
   | "Only on this action, not every writer" | `when_condition` on the action. |
   | "It builds a list of reasons or messages" | A formula per reason and one that joins them, if the row carries them; else a constraint per reason with `collect=True`. |
   | "The source is a chosen child, not a parent" | Derive the chosen row's key (a formula or early event), then `Rule.copy` from it. |
   | "It is request mapping, in the API" | True for copying a field to a column. Not for a decision a rule could make from the stored data: a row that exists only under a condition (logic_patterns.md, Conditional row), a column set from a count or another row. Those belong in `logic/`, where every caller gets them. What only the request knows stays in the service (eg marking a row deleted because the form no longer lists it); what follows from it is logic. |

   *If every requirement has a rule: "None".*

   *Under the table (when it has rows), write this note for the reader, as is:*

   > **To have the AI check these rows,** open a new conversation (a fresh look, not the one that built it) and ask:
   > "Check the Why not rules rows in `<this file>`. For each, read the code at its file:line and say whether rules
   > could do it, using the reasons that do not count in docs/context/implement_requirements.md. Change no code."
   > For one row: "Could R4 be built with rules? See `order_events.py:42`." For a modernization, ask the Manager
   > to "review the modernization of `<project>`": it checks these rows and more, and writes its findings here.

   **Phase 2 — CE / Pattern Assessment**
   Files read: `eai_subscribe.md` *(if EAI)*, `logic_bank_api.md`, `logic_bank_patterns.md`

   | Step | Rule Plan |
   |---|---|
   | Step 1 — [title] | [Rule.count(derive=X) + Rule.formula(derive=Y, derive=Z)] |
   | Step 2 — [title] | [2-message EAI — 8 artifacts confirmed] |

   Anti-patterns confirmed clear:
   - [ ] No parent flag where Rule.count on child table is correct
   - [ ] No `as_expression=lambda row: my_func(row)` — using `calling=my_func`
   - [ ] No `session.query()` inside formula or row_event
   - [ ] EAI: named dict return from mapper confirmed, 2-message design confirmed

   **Implementation Plan** *(ordered steps written before any file was changed)*:

   | Step | What was planned |
   |---|---|
   | 1 | [e.g. "Run DDL + rebuild-from-database — ShipmentXml blob table, prohibited_commodity_count"] |
   | 2 | [e.g. "Write IsdcMapper.py — read sample XML first to identify sections"] |
   | 3 | [e.g. "Write isdc.py — 2-message design, named dict unpack from mapper"] |
   | 4 | [e.g. "Write clvs_eligibility.py — Rule.count + two Rule.formula"] |
   | 5 | [e.g. "Write shipment_matching.py — Rule.row_event, lookup by duty_bill_to_acct_nbr"] |

   ---

   #### Execution Metrics

   | Metric | Value |
   |---|---|
   | Started | [local time, from the `date -u` recorded at STEP 1] |
   | Ended | [local time, at the hand-off] |
   | Active Time | [N min: wall time minus time waiting for the user — from ai_usage.py] |
   | User Wait | [N min (questions and turn ends; wall time N min) — from ai_usage.py] |
   | Phase Times | [assessment N min, DDL + rebuild N, logic N, verification N — from `date` at each phase; omit if not recorded] |
   | Model | [from ai_usage.py] |
   | AI Responses | [from ai_usage.py] |
   | Output Tokens | [from ai_usage.py] |
   | Input Tokens | [from ai_usage.py: N new + N from cache] |
   | Strategy Used | [Brief summary of architectural strategy] |
   | CE Files Loaded | [Exact list of docs/context/*.md files read] |
   | Schema Read First | [Yes — models.py read before any logic or mapper / No] |
   | Sample Data Read | [Yes — message_formats/* read before mapper / No] |
   | Subagent Used | [Yes — N tools, ~M min / No — single pass] |
   | Self-Verification | [Yes — server started, debug endpoint tested, logs checked / No] |
   | Lightweight Checks Used | [Yes — curl + logs/als.log per phase / No] |
   | Gate Test Run Count | [N — 1 = final verification only; >1 = used diagnostically] |
   | Gate Test Purpose | [Final verification / Diagnostic] |
   | Error Correction Loops | [N — "None" if zero] |
   | Long-Run Diagnostics | [Anomalies, token pressure, context drops — "None" if clean] |

   **Time and tokens are measured, never estimated.** The Started to Input Tokens rows are the output of
   `python <Manager>/system/ApiLogicServer-Internal-Dev/ai_usage.py --since <the STEP 1 start>` (it reads the AI tool's
   own session record: Claude Code transcripts). Paste its rows as printed. If it says "not available" (another
   assistant, or no Manager), write that, and give Wall Time from the two `date` values, saying it includes any time waiting for the user. An AI cannot see its own token
   counts: a number it estimates is invented.

   **Error Correction Loops** *(one block per loop; delete section if none)*:

   ```
   Loop 1:
     Symptom:   [what failed or was wrong]
     Diagnosis: [how root cause was found — e.g. "read logs/als.log"]
     Fix:       [what changed]
     Time:      [~N min]
     Root cause type: [CE gap / model hallucination / missing read (schema/sample/training)]
   ```
   *If no loops: "None — implementation passed on first run."*

   ---

   ### 🔴 Review Required
   | Location | Issue | Action |
   |---|---|---|
   | `logic/logic_discovery/[file.py]:NN` | [what was guessed or assumed] | [what dev must check or confirm] |

   **CRITICAL: every row MUST cite the exact file path and line number.**
   Entries without a file reference are not actionable and will be rejected.
   Examples of correct Location values:
   - `logic/logic_discovery/clvs_eligibility.py:42` — specific line
   - `logic/logic_discovery/shipment_matching.py:15-28` — line range
   - `database/models.py` — whole-file decision (no line needed)
   - `integration/row_dict_maps/IsdcMapper.py:88` — mapper decision

   *If none: "None — all decisions were specified or followed standard patterns."*

   ---

   ### 🟡 FYI
   - `logic/logic_discovery/[file.py]:NN` — [one-line description of standard decision made]

   **CRITICAL: every FYI MUST cite the exact file path.**
   Format: `` `path/to/file.py:NN` — description ``
   The file reference tells the developer exactly where to look if they want to verify.
   Examples:
   - `` `logic/logic_discovery/clvs_eligibility.py:12` — used Decimal('3300') for threshold comparison ``
   - `` `integration/row_dict_maps/IsdcMapper.py` — ShipmentCommodity composite PK workaround: inserted via parent.ShipmentCommodityList.append() to avoid UNIQUE constraint on (local_shipment_oid_nbr, sequence_nbr) ``

   </details>

   *(end template)*

   ---

   **Also mandatory — link this ad-libs.md from project_creation_report.md:**

   After writing `docs/requirements/<name>/ad-libs.md`, append one line to
   `docs/requirements/project_creation_report.md`'s `## Use Cases` section (create the
   section if this is somehow the first entry and it's missing):

   ```markdown
   - [<name>](<name>/ad-libs.md) — <one-line summary>, <ISO date>
   ```

   Example: `- [charge_distribution](charge_distribution/ad-libs.md) — cascade allocation, 2026-08-05`

   This keeps `project_creation_report.md` a live index of every use case implemented in
   the project, not just a snapshot from `create` time.


8. **Business Logic Patterns:**
   - NEVER ad-lib business logic or missing conditions that are not explicitly defined in the spec.
     (This is why a missing domain-floor constraint such as `quantity > 0` is asked about, not added: list it as 🔴.)
   - ONE EXCEPTION: a task table's guards (tasks_and_timers.md, section 1, "Guards: the closing check"), eg locked after
     Submit, not your own request. Build them even if the spec is silent, and log each as an ad-lib as that section says.
     They protect the process; they do not decide the business.
   - For derived flags or totals (like `clvs_eligible`), ALWAYS use declarative `Rule.formula` or `Rule.count` derivations instead of imperative `Rule.row_event` loops. `row_event` is for side effects (like sending an email or matching a record), NOT formulas.
