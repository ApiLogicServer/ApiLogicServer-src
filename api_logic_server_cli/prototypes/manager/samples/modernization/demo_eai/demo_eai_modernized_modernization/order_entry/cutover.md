# order_entry: Cutover Notes (for migration; not part of extraction or rebuild)

## Legacy logic to turn off

The whole legacy app (`app/`) is replaced at once: all its logic is in the session listeners of `app/logic.py`, so
there is nothing to disable piecemeal.

## Writers to move

| Writer | Moves to |
|---|---|
| REST clients of `/api/<table>` | the generated API (`/api/<Class>`): a different URL and JSON shape, so every client changes |
| Partners calling `POST /OrderB2B` | the new project's B2B endpoint (keep the path and message format, R9) |
| Producers on Kafka topic `order_b2b` | unchanged topic; stop the legacy consumer (group `demo_eai_native`) before starting the new one, or the two consume the same messages twice |
| Consumers of `order_shipping` | unchanged topic and message (R8) |

## Data

- Keep the legacy database as is: same tables, columns and keys. Add `sys_config` (schema_changes.sql).
- Derived columns are already consistent in the legacy data; check before cutover:
  `customer.balance` = sum of unshipped `order.amount_total`; `order.amount_total` = sum of `item.amount`.
- New customers created by the legacy app have `balance` null (Finding in requirements.md R7); set them to 0.

## Production database checks (Postgres or other)

- `order` is a reserved word: the table name must stay quoted.
- `order.CreatedOn` is mixed case: quoted in Postgres, or it folds to `createdon`.
- Money columns are `DECIMAL` in the DDL but floats in the legacy ORM; choose a precision.
- `INTEGER PRIMARY KEY AUTOINCREMENT` becomes an identity / serial column; reset sequences after loading data.

## Security

- Keycloak realm `kcals` is kept. The `sales` role is faked by `SALES_USERS` (default `u1`); give real users the role in
  the realm before cutover, or keep the mapping.
