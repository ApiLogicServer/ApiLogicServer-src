# Admin App: Help, Suggestions, and Separate Settings Files

**Date:** 2026-12-27
**Status:** Built 2026-12-27, not released: the panel, editing help, suggestions. Not built: separate settings files (section 7), and supplying files with the requirements (section 8).

**What changed while building**

- **The editor is TipTap itself,** which `ra-input-rich-text` wraps. It reads and writes Markdown directly, so there is no conversion through HTML.
- **A file with formatting the editor would lose** (a table, an image) is shown, but cannot be edited in the app.
- **A help file has two sections,** `# List page` and `# Record page`.
- **Editing also needs `APILOGICPROJECT_ENV = dev`,** so it is off in production even if the setting is left on. The setting is on in new projects' `config/default.env`.
- **The older Admin App (SRA) does not show help files.** It still shows `info_list` and `info_show`. Section 6 expected it to work.
- **The status is set by buttons** (Reply only, Decline, Accept; then Mark done), not a list. In a trial, an answer that meant no was left Open.
- **nw uses it:** its help is in `prototypes/nw/ui/admin/help/`, not in `admin.yaml`, which is about 150 lines shorter.
- **The first save of help that was in `admin.yaml`** makes the file for both pages. Some styling is lost.

## TL;DR

- **A side panel** beside each page, with two tabs: **Help** (how to use this page) and **Suggestions** (what should change).
- **People edit both in the app,** not in the IDE.
- **Everything is saved in files, one per table,** so it is in git and the AI can read it.
- **Editing is for development only.** In production, help is shown but cannot be changed.
- **They can also be supplied with the requirements,** in the requirements folder.
- **Hand-made settings move out of `admin.yaml`,** so that file is purely generated.

## 1. Why

The nw sample explains its features with text on each page. That helps people learn the product, and customers could use the same thing to explain their own app. Today it takes HTML inside `admin.yaml`, edited in the IDE.

The Admin App is for prototyping and review. It does not compete with tools that design a UI. These features let people **explain the system, and say what is wrong with it, where they see it**.

## 2. The files

```text
ui/admin/
  admin.yaml                  generated, not edited
  custom/Employee.yaml        show_when, buttons, menu filters, field order
  help/Employee.md            help text, for the list page and the record page
  suggestions/Employee.yaml   what people suggested, and what was decided
```

- **One file per table, not per feature.** Everything about a page is in one place.
- **Only for tables that need one.**
- **Existing projects keep working.** `info_list`, `info_show` and settings in `admin.yaml` are still read. A separate file wins where there is one.

### Why files, not tables

The test: is it about the **app**, or is it the business's **data**? Help, settings and suggestions are about the app, so they belong with the source.

- Text in tables is very hard to source control.
- Nothing is added to the customer's database, and nothing has to be removed before production.
- A decision is kept in git, beside the change it led to.

## 3. Help

- The panel is **beside** the page and stays open while you work. It replaces the box above the page. The **?** button opens and closes it.
- **Edit** opens a rich text editor: people see bold as bold, never the markup. **Save** writes the file.
- **The toolbar has four things: bold, italic, bullets and links.** That is all help text needs, and keeping it short is what makes the conversion below safe.
- **The file is Markdown.** People also write these files by hand (section 8), and a change is easy to read in git.
- **Editor:** `ra-input-rich-text`, from the react-admin team (MIT). Its 5.15.9 release matches the react-admin we use, and it accepts React 19 and MUI 9. Not tried yet.
- **It works in HTML, so we convert on open and on save.** Test this first: open and save a file with no edits, and it must come back unchanged. Include a hand-written file that uses more than the four, such as a heading or a table: it must not be lost. If the conversion is not clean, store HTML instead, with the same editor on screen.
- **Existing help text is HTML** (`info_list`, `info_show`), and is still shown. nw's would be converted once, and may lose some styling.
- `write the admin tour` (`admin_tour.md`) would write these files instead of `admin.yaml`.

## 4. Suggestions

| Field | Example |
|---|---|
| `id` | 3 |
| `page` | list, or record |
| `suggestion` | Show the credit limit here |
| `created_by`, `created_on` | sam, 2026-12-27 |
| `status` | Open, Accepted, Declined, Done |
| `response` | The feedback |
| `decided_by`, `decided_on` | The final call |

- Anyone signed in can add one. Only a reviewer can respond and decide.
- **The AI closes the loop:** "implement the accepted suggestions for Order" reads the file, makes the changes, and marks each one Done.

## 5. Saving, and production

**One setting turns editing on. It is off unless set.**

| | Development, or a shared review server | Production |
|---|---|---|
| **Help** | Shown, and can be edited | Shown |
| **Suggestions** | Shown, and can be added and decided | Hidden |

**Why not in production:** in a cluster each server has its own disk. A save would reach only one of them, and be lost at the next deploy.

**Someone must commit.** On a shared server or a Codespace, edits land in that server's project folder. A redeploy without a commit loses them. The panel shows how many files are not committed, if the project is in git.

## 6. How it would work

- **Reading:** `ui/admin/admin_loader.py` already serves `admin.yaml`. It would add in the `custom/` and `help/` files as it does so. The older Admin App should then work too, with its own help box.
- **Saving:** a new service on the server writes the help and suggestion files.

### Must be right

- **Scripts are blocked when help is shown.** HTML inside a Markdown file is not run, and links may only be web addresses or pages of the app. Today the HTML is trusted, because a developer wrote it. Once users edit it, one user could plant code that runs in another's browser.
- **Roles are checked on the server,** not only by hiding a button. With no security in the project, anyone who can reach a server with editing on can edit.
- **The table name is checked against the known tables,** so a request cannot write any other file.
- **Two people editing:** a save is refused if the file changed since it was opened.
- **When editing is off, the save service is not there at all.**
- **Suggestions must not be served to everyone.** Today `/ui/admin/<path>` returns any file in `ui/admin`, with no login. So `suggestions/` needs its own check: signed in, and only when editing is on.
- **Add the help text after `admin_loader.py` makes its substitutions.** With security off, it replaces the word "authentication" everywhere in the file, which would also change help text that uses it.

## 7. Separate settings

Today, generated lines and hand-made ones are mixed in `admin.yaml`. After a hand edit, a rebuild no longer replaces it. It writes `admin-merge.yaml` beside it, and someone merges the two.

With the settings in `custom/`, `admin.yaml` stays unedited, and rebuild already replaces an unedited file. So the merge step goes away for projects that work this way.

In nw, the help text alone is 151 of `admin.yaml`'s 618 lines.

## 8. Supplying the files with the requirements

The formats are simple, so an author can write these files by hand and include them in the requirements folder, as `message_formats/` is today:

```text
docs/requirements/<name>/
  requirements.md
  message_formats/
  admin/
    custom/Order.yaml
    help/Order.md
```

- **"implement reqs" copies them into `ui/admin/`.** They are requirements, so the AI uses them as given and does not rewrite them.
- **All optional.** Without them, the AI works from the text, as today.
- **Names are checked against the finished models.** The author may write `Order` or `ship_date` before the tables exist. The AI corrects a name that clearly means the same thing and logs it in `ad-libs.md`. A name with no match is logged as Review Required, never dropped silently.
- **After the build, the files in `ui/admin/` are the live ones.** The requirements copy is the record of what was asked for. Running "implement reqs" again must not overwrite help that was edited in the app: it reports the difference instead.
- **The formats must be documented for people,** with a short example of each, not only for the AI.

## 9. Order of work

1. Test the editor's conversion to and from Markdown, on the nw help text
2. The side panel, with help read from files
3. Editing help in the app
4. Suggestions
5. Separate settings files: affects project creation, rebuild and training, so it is its own project

Supplying files with the requirements comes with each part: help files with step 2, settings files with step 5.

From step 2, each step is useful without the next.

## 10. Decisions (agreed 2026-12-27)

1. **Which role edits help and decides suggestions?** One setting that names the role, `sa` in the default users.
2. **How does a `custom/` file change a list of fields?** It names only the fields it changes, plus an optional field order. Fields it does not mention stay as generated, so new columns still appear after a rebuild.
3. **Do we move existing projects?** No. Offer it as a request to the AI: "move my admin.yaml settings to separate files".
4. **Does the app ship with suggestions in git?** Yes. They are the record of why the app changed.

## 11. Related, not included

**Enabled when.** Today `show_when` hides a field. Showing a field that cannot be edited is a separate feature. It would help reviewers, because they can see that the field exists.
