# Admin App (SRA) assessment - Dec 9 2026

An assessment of safrs-react-admin (SRA), the Admin App, written after a day of building, extending and testing it.
It covers what was read and tested, not the whole codebase.

> **How to build, test and ship SRA is in the context engineering (CE), not here.** See
> `system/ApiLogicServer-Internal-Dev/dev-architecture.md` (source: `prototypes/manager/system/ApiLogicServer-Internal-Dev/`):
>
> - "How the Admin App (SRA) gets into GenAI-Logic: build, gold, package": the build, gold's gitignored
>
> `safrs-react-admin-npm-build/`, how a dev environment gets it (`install-ApiLogicServer-dev.sh`), packaging
>
> - "How to test an SRA build": the method
> - `sra-test-plan.md`, next to it: the checklist, expected results, and a record of runs
>
> An AI working in the Manager can follow these directly, including the browser walk.

## Context

- Source: `org_git/safrs-react-admin` (remote thomaxxl/safrs-react-admin; Val has push access).
- Until Dec 2026, every release shipped the March 2025 build, carried forward from venv to venv.
- Dec 9 2026: rebuilt as **SRA 0.2.0**, with action buttons (`actions:` in `admin.yaml`, calling `@jsonapi_rpc`
  methods) and a fix so Keycloak logins show the server's error message. Built, tested (nw tour plus actions on
  Keycloak, all passing), and copied into gold. Not committed.

## Good

- **The design is right.** Everything comes from `admin.yaml`: lists, record pages, joins, lookups, cascade add,
  `show_when`, info text, and login for SQL or Keycloak. One generated file gives a working multi-table app.
- **It's cheap to extend.** Action buttons were about 60 lines in one file (`components/DynInstance.tsx`), because
  the call they needed (`dataProvider.execute`) was already there.
- **It does more than people notice.** All 18 checks of the nw tour passed on a 2025 codebase rebuilt with today's tools.

## Concerns

1. **Its toolchain is end-of-life.** Create React App (react-scripts 5) is deprecated, on eslint 8 and many
   deprecated packages. It builds today on Node 22. When it stops, the fix is a move to Vite: days, not hours.
1. **One person knows it.** No tests (the two test files are template stubs), 377 lint warnings, and dead weight:
   two `landing` folders, a second copy of the API client (`landing2/rav4-jsonapi-client`), and WebGenAI/ApiFab
   screens in a bundle of about 7 MB.
1. **Rough edges cost users time.**

   - The cached-config trap: SRA caches each project's `admin.yaml`, login settings included, in localStorage by
     address, so a second project on `localhost:5656` can run with the first one's settings ("Missing
     Authorization Header" after an apparently good login). It has cost hours.
   - After adding a child row, the parent's derived fields on the same page stay stale until a reload.
   - Empty dates show "Invalid Date".
   - The Keycloak client dropped the server's error body (fixed in 0.2.0).
1. **`show_when` runs `eval`** over strings from `admin.yaml`. Fine for a file the developer writes, but fragile:
   an unquoted value starting with `[` makes the whole `admin.yaml` fail to load.

## Recommendation

Keep it, and treat it as something we maintain rather than a black box.

- **Now (cheap):** fix the stale parent refresh and "Invalid Date", and make the cached config check the project
  or version before reusing it. That removes the trap for good.
- **Soon:** automate the nw smoke test (`sra-test-plan.md`, Part 1), run by hand after each SRA build.
- **Later, only if CRA breaks:** move to Vite, pruning the dead code at the same time.

## Update - Dec 10 2026: SRA 0.3.0

The "Now" items are done, tested (`sra-test-plan.md`, all three parts) and in gold's `safrs-react-admin-npm-build`:

- **Stale-config trap:** `src/index.tsx` fingerprints the served `admin.yaml` and clears the cached settings when it
  changes (the theme is kept). Switching Keycloak → nw → Keycloak on 5656 needed no storage clearing.
- **Stale parent:** `DynReferenceCreate.tsx` refreshed before the save finished (Save) or not at all (Save and add
  another); both now refresh after it. Save and Show no longer goes to `#/Order/<id>` for every child.
- **"Invalid Date":** the client sends `-` for empty values; `SafeDateField` (`DynFields.tsx`) shows it as `-`.
- **show_when quoting:** a parse error in `admin.yaml` now shows a red banner with the reason and line, and the hint
  to quote the expression (`Config.ts`; the Configuration page has its own message).
- **Set-value actions:** an action can set column values instead of calling a server method: `set: {Ready: true}` in
  `admin.yaml` (with an optional `show_when`, eg `record["Ready"] != true`). The click sends a PATCH of just those values
  (`dataProvider.update` in `DynInstance.tsx`), so the rules run as for any update. For a ready flag or a status, no
  `@jsonapi_rpc` method is needed. Tested in `sra-test-plan.md`, check 9 (nw's Make Ready: one PATCH, and the Customer's
  balance rises by the Order's total).
- Also: themes Forest (default) and Violet (`src/themes.ts`), the Slack button removed, parent links follow the theme.

Still open: "Soon" and "Later" above.

&nbsp;

## Test With Claude

`samples/nw_sample` has an admin app with on-screen text for explaining SRA features to users.

Claude can use it to run through the test suite. Takes about 5 min.
