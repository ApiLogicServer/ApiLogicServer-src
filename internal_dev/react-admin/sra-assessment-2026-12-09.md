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

&nbsp;

## Rewrite: Val's goals (Dec 24 2026)

First thoughts, not a plan. This revisits the "Keep it" recommendation above, prompted by Thomas's playbook (next section).

1. **Must work with the current `admin.yaml` format**, possibly with a trivial, no-hands upgrade.
2. **Support update on the list**, including lookups.
3. **Support filters on start-menu transitions.**
4. Beyond that, **take advantage of any recent improvements**.
5. **Not optional:** `show_when` and the other `admin.yaml` features SRA has today, and the **home page** (`home.js`), which we
   use for dashboards.
6. **No other constraints.** The look and feel may differ from SRA, as long as it is better.

Notes on these (Claude, from reading code; nothing has been run):

- **Goal 1:** the biggest constraint. The test is that nw's `admin.yaml` and a Keycloak project's both run unedited,
  and `sra-test-plan.md` passes.
- **Goal 2: edit whole rows, not one column at a time** (Val, Dec 24: "I want to add a line item, change it"). On an
  Order's Items: add a row in the grid, pick the Product (lookup), enter the quantity, save once; change a row the same way.
  - One save per row is one transaction, so the rules see the whole row. A rejection keeps the row open, with the
    rule's message.
  - After a save, refresh the row and its parent: the rules set the price, the amount and the Order total.
  - Free react-admin (`ra-ui-materialui` 5.15.9) has only `InPlaceEditor`, for one value: not enough. Candidate: MUI X Data
    Grid (`@mui/x-data-grid`, MIT), which has a row edit mode. Its fit with react-admin, and lookups in it, need a trial.
- **Goal 3:** read here as "a menu item opens a list already filtered" (eg, Orders not Ready). **To confirm with Val.**
  Today each menu item is one resource with no filter (`src/components/Menu.tsx`, `SRAMenuItemLink`), so this
  needs a new, optional `admin.yaml` entry.
- **Goal 5:** keep the `home.js` contract as is (`settings: HomeJS` names the script, and its `getContent()` returns the page's
  HTML), so existing projects' dashboards keep working. For `show_when`, accept today's expressions, without `eval`.

### Which UI libraries (Claude's recommendation, Dec 24 2026: not yet tried)

**React-admin 5 on MUI 9, with MUI X Data Grid for editable rows, built with Vite.**

- **React-admin is the part to keep:** lists, forms, lookups, login and validation are done, and Thomas's client plugs into it.
- **MUI 9, not 7:** 9 is current (9.6.0). React-admin 5.15.9 and Data Grid 9.20.0 both accept 7 or 9. Thomas's starter uses 7.
- **Data Grid decides it:** whole-row editing (goal 2), free (MIT).
- **Runner-up: [shadcn-admin-kit](https://github.com/marmelab/shadcn-admin-kit)** (MIT), React-admin's own core with a different look, no
  MUI. Fresher look, but we would have to find or build the editable grid. The yaml and data code would carry over.
- **Not recommended:** starting without React-admin (eg Refine, or TanStack Table alone): more to build and maintain.

&nbsp;

## What `admin.yaml` does today: the checklist for goal 1 (Dec 24 2026)

From SRA's source, the 72 `admin*.yaml` files in gold, and Docs `Admin-Customization.md`. Read, not run.

| Area | Settings | What the rewrite must do |
|---|---|---|
| **App** | `api_root`, `authentication` (`endpoint`, or `keycloak`: `url`, `realm`, `clientId`) | No login, SQL login, Keycloak login |
| **App settings** | `HomeJS`, `max_list_columns`, `style_guide.admin_theme`, `info_toggle_checked` | Dashboard home page, columns per list, color theme, info text on or off |
| **Page** | order in the file, `label`, `user_key`, `info_list`, `info_show`, `hidden` | Menu order and captions, the name shown for a row, help text, pages kept out of the menu |
| **Field** | order in the file, `name`, `label`, `type`, `required`, `search`, `sort`, `info`, `hidden`, `show_when` | Column and field order, input by type (date, decimal, boolean, textarea, image...), sort (also `DESC`), info popover |
| **Relationships** | `tab_groups`: `name`, `label`, `direction`, `fks`, `resource` | Child tabs, lookups, and joins (the parent's `user_key` in place of the foreign key), including multi-column keys |
| **Actions** | `actions`: `name`, `label`, `show_when`, `set` | Buttons that call a server method, or set column values |
| **Custom code** | `component`, `user_component`, and page overrides (`list`, `show`, `create`, `buttons`) | Rare in our files; needs a decision: support, or replace with the playbook's custom pages |

**Easy to miss**

- **`show_when` has two dialects.** Fields allow only `record["Type"] == "hourly"` (letters only: no underscores, no
  numbers) and `isInserting`, joined by `&&` or `||`. Actions allow any JavaScript, and ours use `[...].includes(record["status"])`. Use one evaluator that
  takes both; that also removes the underscore limit the project CE works around.
- **`show_when` reacts while typing** in a form, not only on load.
- **Lookups show the target's first `search` field;** joins show its `user_key`.
- **Two older layouts** are still in some files: `tab_groups` as a map instead of a list, and `columns`/`relationships`.

**In the files, but SRA ignores them:** the rest of `style_guide` (date and currency formats, `edit_on_mode`, `new_mode`...), and
`properties_ref`'s `allow_insert`, `allow_update`, `allow_delete`, `menu`, `lookup`. Not needed for compatibility.

&nbsp;

## Packaging for a rewrite (Dec 24 2026)

**Today:** SRA is a separate project. We build it and paste the minified build into gold,
`api_logic_server_cli/create_from_model/safrs-react-admin-npm-build/`. Full procedure: `dev-architecture.md`, "How the Admin App (SRA)
gets into GenAI-Logic".

**Keep:** a separate project, and shipping only the minified build inside the package. Users need no Node or npm, and
projects pick up a new Admin App when they upgrade GenAI-Logic.

**Change (Claude's recommendation, not decided):** replace the hand paste. That folder is gitignored, and a new dev setup copies it
from the previous release, so nothing in gold records which build shipped or which source made it.

1. Commit and tag the source. The build attaches to that tag as a GitHub release.
2. Gold holds a one-line file naming the version, which is committed.
3. A small script downloads that version into `safrs-react-admin-npm-build/`. The dev install and the release both use it.

&nbsp;

## First trial: `org_git/genai-logic-admin` (Dec 24 2026)

A new app, built from scratch on the libraries recommended above. Its README says how to run it, what is new and what is missing.

- **Tested in Chrome:** the nw tour (14 browser tests) and the basic_demo_states tour on Keycloak (2). All 72 gold `admin*.yaml` files are read, unedited.
- **Size:** about 1.6 MB, against SRA's 57 MB (27 MB of that is debug files).
- **Own API client, not Thomas's `safrs-jsonapi-client`:** his ignores the search box so far, and sends every column on an update instead of the changed ones.
- **Server finding:** when a resource has two or more `search` fields, the server requires the text in ALL of them (`SAFRSBaseX._s_filter`
  joins with `and_`), so on nw's Customer, searching "Alfreds" finds nothing. SRA has the same problem. Lookups in the new app work around it; list search needs a server fix.

&nbsp;

## Thomas's playbook (Dec 24 2026)

Thomas (SRA's author) suggested his playbook as input. It is linked from the README of safrs 3.3.0rc1 on TestPyPI, but
it is not in the package: it is in the safrs repository.

- [safrs_playbook](https://github.com/thomaxxl/safrs/blob/master/safrs_playbook/README.md): a small starter app (FastAPI and React-admin) with short how-to pages
- [safrs-jsonapi-client](https://github.com/thomaxxl/safrs-jsonapi-client): the data library it uses
- [app_gen_playbook](https://github.com/thomaxxl/app_gen_playbook): an older, much larger multi-agent process for generating whole apps. Probably not the one he means: ask him.

**Worth taking**

- **Current tools:** React 19, React-admin 5.14, MUI 7, Vite 7. SRA is on React 18, MUI 5 and Create React App (concern 1).
- **Small:** one 85-line file (`starter/frontend/src/resources.tsx`) builds the list, show, create and edit pages from the yaml.
- **Replaceable pages:** a custom page can be swapped in for one resource.
- **Browser tests** (Playwright), which SRA lacks (concern 2).

**Fit with our `admin.yaml` (goal 1)**

- **Read by his client:** `api_root`, `resources`, `type`, `user_key`, `attributes` (name, type, search, required) and
  `tab_groups`. These are the same names we use.
- **Not read by it:** `label`, `show_when`, `actions`, `info_list` / `info_show`, `authentication`, `settings`. It keeps the
  original yaml (`schema.raw`), so our pages could read them from there, with no format change.
- **Placeholders are not a problem:** our server fills in `api_root` (`{http_type}://...`) and `authentication` before sending
  the yaml to the browser (`ui/admin/admin_loader.py`).

**Missing from the starter**

- Login (SQL or Keycloak), `show_when`, and buttons from `actions:` (its Submit button is written for Order only)
- Its server is FastAPI and ours is Flask. The UI should mostly carry over: not tested.

**Next step:** in a scratch folder, point his starter UI at nw and its real `admin.yaml`, and list what works as is and what
has to be added. Decide on the rewrite after that.
