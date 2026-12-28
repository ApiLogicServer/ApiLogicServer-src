# Security fix for projects with an added database

**Who needs this:** projects that ran `add-auth` with SQL security, or `add-db`. This includes projects created from Northwind (nw).

**What was wrong:** tables in an added database did not require sign-in, even with security on. With SQL security, that includes the user tables. Your main database was not affected.

**Releases affected:** from about 14.00.46 (December 2024) through 17.07.09. Earlier releases were not checked.

**New projects** created with this release are fixed. **Upgrading does not fix an existing project,** because the change is in the project's own files.

&nbsp;

## Fix an existing project

**In a hurry?** Delete `api/api_discovery/authentication_expose_api_models.py` and restart. This closes the user tables, and login still works. You lose the app for managing users until you do step 2. It does not close other added databases.

1. **Upgrade,** then refresh your Manager:

    ```bash
    pip install --upgrade ApiLogicServer
    genai-logic start --clean --no-open-manager
    ```

2. **SQL security:** from the Manager folder, copy the new file into your project:

    ```bash
    cp samples/basic_demo_process/api/api_discovery/authentication_expose_api_models.py <your-project>/api/api_discovery/
    ```

3. **Each other added database** (here, `Todo`): copy the same file over `<your-project>/api/api_discovery/Todo_expose_api_models.py`, then edit the copy:
    - Change `database.database_discovery.authentication_models` to `database.Todo_models` (2 places)
    - Change `ADMIN_ONLY = True` to `ADMIN_ONLY = False`

4. **Restart, and check.** Signed out, each of these should now answer 401:

    ```bash
    curl -i http://localhost:5656/api/authentication-User
    curl -i http://localhost:5656/api/Todo-Todo
    ```

&nbsp;

## If others could reach your server

With SQL security, treat the user tables as exposed:

- **Change every password.** By default they are stored as entered, so anyone who read the table has them.
- **Check who has which role,** `sa` above all, and look for users you did not add.
- **Change any database passwords** kept in the `connection_string` column of the `Apis` table.

&nbsp;

## What changes

- **Added databases require sign-in,** like your main database. Your grants then apply.
- **Only an administrator (role `sa`) can use the user tables.**
- **Password values are never returned.** An administrator can still set them.
- **With security off,** nothing is checked, as before.

A program that read these tables without signing in now has to sign in.

&nbsp;

## To add rows in these apps

Adding a row in the Admin App for an added database used to fail with "Invalid type member". New projects are fixed. In an existing project, edit `ui/admin/Todo_admin.yaml` and `ui/admin/authentication_admin.yaml`: on each table's `type:` line, remove the database name. For example, `type: Todo-Todo` becomes `type: Todo`.
