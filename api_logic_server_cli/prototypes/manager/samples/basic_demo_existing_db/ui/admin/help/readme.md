# Help and suggestions for the Admin App's pages

The **?** button on a page opens a panel beside it, with two tabs: **Help** and **Suggestions**. Each table has its own files:

```text
ui/admin/help/Order.md              how to use the Order pages
ui/admin/suggestions/Order.yaml     what should change, and what was decided
```

**Edit them in the panel,** or here. Then commit them: they are part of the project's source.

## A help file

The name is the table's name in `admin.yaml`. Each page has a section. Both are optional, and text above them shows on both pages.

```markdown
# List page

Orders wait here until they are approved.

- Press **Add** to enter one
- See the [approval policy](https://example.com/policy)

# Record page

Press **Submit** when the Items are complete.
```

The panel's editor has **bold**, *italic*, bullets and links. You can write other Markdown here, such as a table. It is shown, but
a page that has something the editor cannot keep is not opened for editing in the app, so nothing is lost.

A help file replaces `info_list` and `info_show` in `admin.yaml` for its table.

## A suggestions file

```yaml
- id: 1
  page: record            # or list
  suggestion: Show the **credit limit** here
  created_by: sam
  created_on: '2026-12-27'
  status: Accepted        # Open, Accepted, Declined, Done
  response: Agreed, next to the balance
  decided_by: admin
  decided_on: '2026-12-28'
```

Ask your AI assistant: "implement the accepted suggestions for Order".

## Who can edit, and where

Editing is for development: `APILOGICPROJECT_ADMIN_EDIT` in `config/default.env`. In production, help is shown and nothing can be changed.
