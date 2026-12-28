---
title: Admin App (SRA) Test Plan
Description: Manual browser test of a safrs-react-admin build, before it goes into gold
Source: ApiLogicServer-src/prototypes/manager/system/ApiLogicServer-Internal-Dev/sra-test-plan.md
version: 1.3
changelog:
  - 1.3 (Dec 27 2026) - nw's tour moved to ui/admin/help/*.md, which SRA does not show. Read it from the files. To test gla, see genai-logic-admin's README, "Test".
  - 1.2 (Dec 14 2026) - The tours are the test script. nw's tour (prototypes/nw/ui/admin/admin.yaml) gained Themes, the
    parent total refreshing, and Actions (Make Ready); basic_demo_states' admin.yaml gained an Order tour (buttons follow
    the state, a rule's message on a refused action). Part 2 now runs the shipped states sample, not a hand-edited copy.
    Rule: an SRA feature is not done until a tour explains it (do, observe, because).
  - 1.1 (Dec 10 2026) - SRA 0.3.0: the stale-config trap is guarded (Part 3 checks it); both known issues fixed
    (Invalid Date, stale parent); step 11 no longer needs a reload; Part 3 adds themes, the show_when error banner,
    and Save and Show from a child form.
  - 1.0 (Dec 9 2026) - First version, written while testing SRA 0.2.0 (action buttons). Walks the nw_sample tour
    (home page, then each page's info text), then the action buttons on Keycloak.
---

# Admin App (SRA) Test Plan

Run this after building SRA (`npm run build` in `org_git/safrs-react-admin`), **before** copying the build into gold.
How SRA gets into GenAI-Logic: `dev-architecture.md`, "How the Admin App (SRA) gets into GenAI-Logic".

**The tours are the test script.** The info text on each page (the (?) icon, from `info_list` / `info_show` in
`admin.yaml`) tells a user what to do, what to observe, and why: an action, an expected result and a reason, which is a
test. Part 1 follows the nw tour, Part 2 the basic_demo_states tour (action buttons, Keycloak). Part 3 is what no user
would do (bad YAML, switching projects). Run them on scratch copies, never on `samples/`.

**For nw, read the tour from its files** (Dec 27 2026): `prototypes/nw/ui/admin/help/*.md`. nw's `admin.yaml` no longer has
`info_list` or `info_show`, and SRA does not show help files, so rows 3 and 4 below do not apply. basic_demo_states' tour is still in its `admin.yaml`.

**To test gla (the default Admin App), do not use this plan.** Its tests are automated: genai-logic-admin's README, "Test".

**When SRA gains a feature, add a tour entry** (in the existing do / observe / because style) to the sample that has it,
then a row here. Gold: `prototypes/nw/ui/admin/admin.yaml` and
`prototypes/manager/samples/data_modeling/basic_demo_states/ui/admin/admin.yaml`. Plain YAML text cannot contain
": " (write `&#58;`), or the whole file fails to load.

## ⚠️ Before every run: the stale-config trap

SRA caches `admin.yaml` (including its login settings) in the browser's localStorage, keyed by address. Run two
projects one after the other on `localhost:5656` and the second can run with the first one's settings.

**SRA 0.3.0 and later guard against this:** on start, the app compares a fingerprint of the served `admin.yaml` with
the one it cached, and clears its cached settings when they differ (it keeps the theme). Part 3 checks the guard.
For an older build, clear the storage by hand as below.

- **Symptoms:** "401 Missing Authorization Header" after a login that seemed to work; a login form that never calls
  `/api/auth/login` (check the server log); a home page or menu from another project; `admin.yaml` edits not showing.
- **Fix:** clear the site's storage before starting the next project. In the browser console:
  `localStorage.clear(); sessionStorage.clear()`, then open `http://localhost:5656/` (not a deep link).
- **Don't dodge it with another port for nw:** nw's `admin.yaml` (`settings.HomeJS`), its home page's Stop link, and
  Employee photo URLs in its database all name `localhost:5656`. On another port the home page falls back to a
  generic "Project Info" panel, and those links break.

## Setup

```bash
# from the Manager root, venv active.  SCRATCH = any folder outside the Manager
rsync -a --exclude logs/ samples/nw_sample/ $SCRATCH/nw/ && mkdir -p $SCRATCH/nw/logs
cd $SCRATCH/nw
APILOGICPROJECT_SRA=<path to the new build>/build python api_logic_server_run.py
curl -s localhost:5656/admin-app/index.html | grep -o 'main\.[a-f0-9]*\.js'   # must be the NEW build's main.js
```

Without `APILOGICPROJECT_SRA` the server uses the installed build. To compare with it, stop the server, clear the
site's storage, and start again without the variable.

## Part 1 - the nw tour (SQL login)

Log in as `admin` / `p`. Expected results are what the Dec 2026 run saw.

| # | Page | Do | Expect |
|---|------|----|--------|
| 1 | Home | open `http://localhost:5656/` | nw's home page: 3 charts (Sales by Category, Number of Sales per Category, Order Count by Month), then "Welcome to GenAI-Logic/API Logic Server - Sample" |
| 2 | Home | check its links | Swagger (`/api`) and every Docs link answer |
| 3 | Category | open | info text shown on the page (`info_toggle_checked`); **8** rows |
| 4 | Category | click (?) | the same info, in a dialog |
| 5 | Customer | search `z` | 2 of 95 |
| 6 | Customer | sort by Company Name, both directions; page 2 | ALFKI first, then WOLZA first; "26-50 of 95" |
| 7 | Customer ALFKI | open the record page | tab "Placed Order List", 6 Orders, Employee shown by name (automatic join) |
| 8 | Customer ALFKI | Add New Order | form hides Id, Amount Total, Shipped Date (`show_when: isInserting == false`); Customer filled in as ALFKI (cascade add) |
| 9 | new Order | pick an Employee (lookup), enter Ship Name, Save and Show | record page of the new Order; Order Date set by logic |
| 10 | new Order | Add New OrderDetail: Quantity 2, Product Chang | form hides the Order id, Unit Price, Amount; the row shows Unit Price 19, Amount 38 |
| 11 | new Order | look at the Order, no reload | Amount Total 38, Order Detail Count 1 (before 0.3.0: only after a reload) |
| 12 | OrderDetail | Edit, change Product to Chai (lookup), Save | Unit Price 18, Amount 36; the Order's Amount Total 36 |
| 13 | Employee 6 (Suyama) | open | no Dues field (Employee Type is Commissioned) |
| 14 | Employee 10 (Steele) | open | Dues shown (Hourly); photo shown; Proper Salary (derived attribute) shown |
| 15 | Employee 6 | Edit, change Employee Type to `Hourly` (don't save) | Dues appears as you type |
| 16 | Department | open | 8 rows as admin |
| 17 | Logout, log in as `u1` / `p` | Category | **1** row |
| 18 | Logout, log in as `s1` / `p` | Customer; Department | **1** Customer; **7** Departments (the one with SecurityLevel > 0 is filtered) |
| 19 | Category (as admin) | the tour's Themes: UI Settings, theme Violet | purple top bar, links and buttons; kept after a reload |
| 20 | Order 11079 (or any not-Ready Order) | the tour's Actions: Make Ready | "Make Ready: done"; Ready ✓; the button hides; the server log shows one PATCH; the Customer's balance rises by the Order's total |

Use the Logout menu between users. Removing the token by hand leaves the old user name in the header.

## Part 2 - the basic_demo_states tour: action buttons, on Keycloak

A scratch copy of `samples/data_modeling/basic_demo_states` (its shipped `admin.yaml` has the `actions:` and the tour;
the methods are in `database/customize_models.py`). Needs the Keycloak container (`docker ps` shows `keycloak`).
Log in through the Keycloak page as `u2` / `p` (a manager in the kcals realm). Open Order 2; its page shows the tour.

| # | Do | Expect |
|---|----|--------|
| 1 | open Order 2 (Started) | buttons Submit, Cancel (plus Info, Edit) |
| 2 | Submit | "Submit: done"; status Submitted; buttons now Invoice, Ship, Cancel |
| 3 | Ship (not paid) | red notification with the rule's own message ("Order 2 must be Paid before it is Shipped ..."), not "BAD REQUEST" |
| 4 | Invoice, then Pay, then Ship | each "done"; Shipped, date_shipped set; no action buttons left |
| 5 | Order 6 (Discount Review) | Approve Discount and Reject Discount, as u2 (a manager) |

## Part 3 - SRA 0.3.0 additions

| # | Do | Expect |
|---|----|--------|
| 1 | open any page, default theme | Forest: dark green top bar, green links and buttons; no Slack button in the toolbar |
| 2 | (themes and Make Ready are now in the nw tour, Part 1 rows 19 and 20) | |
| 3 | a record page with an empty date | `-`, not "Invalid Date" |
| 4 | a parent record page: Add New (child), Save | the parent's sums and counts update at once, no reload |
| 5 | Add New (child), Save and Show | opens the new child's own record page (before 0.3.0 it always went to `#/Order/<id>`) |
| 6 | in a scratch project, write an unquoted `show_when: ["A", "B"].includes(...)`, reload | red banner at the bottom: "Failed to load admin.yaml: <reason> (line:col). If it is a show_when, quote the expression" |
| 7 | restore the file, reload | the app loads normally, no storage clearing |
| 8 | stop the project, start a different one on 5656 (Keycloak project, then nw with SQL login), open `http://localhost:5656/` | the second project's login, menu and data, with no storage clearing; the theme choice kept |

## Known issues

- None from the Dec 9 list: "Invalid Date" and the stale parent are fixed in 0.3.0.

## Record of runs

| Date | Build | Part 1 | Part 2 | Notes |
|------|-------|--------|--------|-------|
| Dec 9 2026 | SRA 0.2.0 (`main.a02b44b3.js`) | pass | pass | run on port 5757: home page, Stop link and Suyama's photo broke (port, not SRA) - hence "use 5656" above |
| Dec 10 2026 | SRA 0.3.0 (`main.a85be5b1.js`) | pass | pass | Part 3 pass. Part 1 step 4 ((?) dialog) not exercised. Part 2 used an empty Order's Submit for the rejection ("must have at least one Item") instead of Ship. No storage clearing at any point, across Keycloak → nw → Keycloak |
