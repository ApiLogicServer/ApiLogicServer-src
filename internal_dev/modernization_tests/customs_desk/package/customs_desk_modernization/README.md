# customs_desk: Modernization Package

An extraction package (extraction.md), **not a project**: no project commands here. A hand-written reference
extraction for the customs_desk modernization test (`internal_dev/modernization_tests/customs_desk/`).

- **System:** BrokerWorks customs declarations (synthetic legacy, Java EE style), modernized as project `customs_desk/`
- **Legacy source:** `internal_dev/modernization_tests/customs_desk/legacy` (Oracle DDL, JPA entities, a rule-set XML of
  ordered actions, required-field SQL scripts)
- **Dev database:** `customs_desk.sqlite`, built by `build_dev_db.py` from `legacy_schema.sql` (a copy of `legacy/db/schema.sql`)

## Process order

| # | Process | Status | What it does | Tables |
|---|---|---|---|---|
| 1 | `declaration_lifecycle` | extracted 2026-12-15 (reference) | save, totals, status, submit checks, authority responses, cancel, copy, timeout | all 6 |

## Open decisions (from declaration_lifecycle)

1. Timeout hours and value tolerance as SysConfig columns? (section 9)
2. A foreign key for `AGENCY_CD`? (section 9)

## Schema additions log

| Process | Addition |
|---|---|
| declaration_lifecycle | `sys_config` (timeout_hours, value_tolerance_pct, default user); 6 foreign keys the legacy left to JPA (build_dev_db.py) |
