# Build log: declaration_lifecycle (customs_desk)

Assistant and model: Claude Code, claude-opus-5-5 (subagent run of the customs_desk build-only test). Times UTC, 2026-12-16.
Mode: FULL (Docker running; Kafka broker `broker1` already running, used live).

| Step | Start | End | Result |
|---|---|---|---|
| Check Docker / Podman | 04:41:29 | 04:41:29 | Docker running (no Podman): full mode |
| Build the dev database | 04:41:33 | 04:41:33 | ✅ 6 tables, foreign_key_check empty |
| Create project customs_desk | 04:41:33 | 04:41:35 | ✅ |
| Apply schema_changes.sql, rebuild models | 04:44:15 | 04:44:30 | ✅ (with the build's own DDL, database/ddl_declaration_lifecycle_build.sql) |
| Implement requirements | 04:44:30 | 04:49:32 | ✅ 32 rules, 8 logic files; smoke-tested, database restored after |
| Verify message subscriptions (all topics) | 04:49:32 | 04:49:57 | ✅ authority_response_in live (KAFKA_SERVER set in config/default.env): blob 1 processed, A...0003 released |
| Logic diagram for each requirement | 04:49:57 | 04:49:57 | ✅ 8 diagrams |
| Create tests (default names) | 04:50:39 | 04:52:52 | ✅ 51 scenarios, 7 features; test_plan.md |
| Run the tests | 04:52:52 | 04:53:12 | ✅ 51 passed (2nd run; 1st: 1 undefined step, fixed) |
| Requirements traceability report | 04:53:26 | 04:53:26 | ✅ 7 of 7 implemented and tested (re-run after ad-libs.md was completed) |
| Modernization report | see below | | |
| Modernization report | 04:54:38 | 04:54:38 | ✅ docs/requirements/Modernization Report.md |
