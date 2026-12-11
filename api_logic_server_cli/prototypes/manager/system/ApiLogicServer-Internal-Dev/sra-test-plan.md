---
title: Admin App (SRA) Test Plan
Description: Manual browser test of a safrs-react-admin build, before it goes into gold
Source: ApiLogicServer-src/prototypes/manager/system/ApiLogicServer-Internal-Dev/sra-test-plan.md
version: 1.1
changelog:
  - 1.1 (Dec 10 2026) - SRA 0.3.0: the stale-config trap is guarded (Part 3 checks it); both known issues fixed
    (Invalid Date, stale parent); step 11 no longer needs a reload; Part 3 adds themes, the show_when error banner,
    and Save and Show from a child form.
  - 1.0 (Dec 9 2026) - First version, written while testing SRA 0.2.0 (action buttons). Walks the nw_sample tour
    (home page, then each page's info text), then the action buttons on Keycloak.
---

# Admin App (SRA) Test Plan

Run this after building SRA (`npm run build` in `org_git/safrs-react-admin`), **before** copying the build into gold.
How SRA gets into GenAI-Logic: `dev-architecture.md`, "How the Admin App (SRA) gets into GenAI-Logic".

Part 1 follows the nw tour: the home page, then the info text on each page (the (?) icon). Part 2 covers what the
tour does not: action buttons, and Keycloak login. Both run on scratch copies, never on `samples/`.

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

Use the Logout menu between users. Removing the token by hand leaves the old user name in the header.

## Part 2 - action buttons, on Keycloak (SRA 0.2.0)

Needs a project with `@jsonapi_rpc` action methods and `actions:` in `admin.yaml`, and the Keycloak container
running (`docker ps` shows `keycloak`). The Dec 2026 run used a scratch copy of the blind-built `basic_demo_states`,
with methods `submit`, `invoice`, `pay`, `ship`, ... added in `database/customize_models.py`, each setting
`Order.action` and committing.

```yaml
# ui/admin/admin.yaml - quote every show_when: one that starts with [ is read as a YAML list,
#                       and then the whole admin.yaml fails to load ("Failed to parse yaml" in the console)
  Order:
    actions:
    - name: submit                       # POST /api/Order/<id>/submit
      label: Submit
      show_when: 'record["fulfillment_status"] == "Started"'
```

Log in through the Keycloak page as `u2` / `p` (a manager in the kcals realm).

| # | Do | Expect |
|---|----|--------|
| 1 | open a Started Order's record page | buttons Submit, Cancel (plus Info, Edit) |
| 2 | Submit | "Submit: done"; status Submitted; buttons now Invoice, Ship, Cancel |
| 3 | Ship (not paid) | red notification with the rule's own message ("An Order must be Paid before it is Shipped ..."), not "BAD REQUEST" |
| 4 | Invoice, then Pay, then Ship | each "done"; Shipped, date_shipped set; no action buttons left |

## Part 3 - SRA 0.3.0 additions

| # | Do | Expect |
|---|----|--------|
| 1 | open any page, default theme | Forest: dark green top bar, green links and buttons; no Slack button in the toolbar |
| 2 | UI Settings, theme Violet (or `localStorage.ThemeColor = "violetTheme"`, reload) | purple top bar, links and buttons |
| 3 | a record page with an empty date | `-`, not "Invalid Date" |
| 4 | a parent record page: Add New (child), Save | the parent's sums and counts update at once, no reload |
| 5 | Add New (child), Save and Show | opens the new child's own record page (before 0.3.0 it always went to `#/Order/<id>`) |
| 6 | in a scratch project, write an unquoted `show_when: ["A", "B"].includes(...)`, reload | red banner at the bottom: "Failed to load admin.yaml: <reason> (line:col). If it is a show_when, quote the expression" |
| 7 | restore the file, reload | the app loads normally, no storage clearing |
| 8 | stop the project, start a different one on 5656 (Keycloak project, then nw with SQL login), open `http://localhost:5656/` | the second project's login, menu and data, with no storage clearing; the theme choice kept |
| 9 | nw Order 11079 (or any not-Ready Order): Make Ready (`set: {Ready: true}` in nw's admin.yaml) | "Make Ready: done"; Ready ✓; the button hides; the server log shows one PATCH; the Customer's balance rises by the Order's total |

## Known issues

- None from the Dec 9 list: "Invalid Date" and the stale parent are fixed in 0.3.0.

## Record of runs

| Date | Build | Part 1 | Part 2 | Notes |
|------|-------|--------|--------|-------|
| Dec 9 2026 | SRA 0.2.0 (`main.a02b44b3.js`) | pass | pass | run on port 5757: home page, Stop link and Suyama's photo broke (port, not SRA) - hence "use 5656" above |
| Dec 10 2026 | SRA 0.3.0 (`main.a85be5b1.js`) | pass | pass | Part 3 pass. Part 1 step 4 ((?) dialog) not exercised. Part 2 used an empty Order's Submit for the rejection ("must have at least one Item") instead of Ship. No storage clearing at any point, across Keycloak → nw → Keycloak |
