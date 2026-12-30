# The business change, in the Agent window

From Claude Code's own record of the conversation, Dec 29 2026. Commands it ran are left out.

---

**You** (16:21:30)

on basic_demo_process_change, show me the Check Credit Requirement

---

**AI** (16:21:43)

Here is the **Check Credit** requirement for `basic_demo_process_change`, from `docs/requirements/check_credit/requirements.md`:

> **Check Credit**, on placing orders:
>
> 1. The Customer's balance does not exceed the credit limit.
> 2. The Customer's balance is the sum of the unshipped, not Cancelled, Order amount_total.
> 3. The Order's amount_total is the sum of the Item amount.
> 4. The Item amount is the quantity * unit_price.
> 5. The Item unit_price is copied from the Product unit_price.

The rules that implement it are in `logic/logic_discovery/order_to_cash/place_order/check_credit.py:25-30`:

| # | Rule |
|---|---|
| 1 | `Rule.constraint` on `Customer`: `balance <= credit_limit` (named `credit_limit_check`) |
| 2 | `Rule.sum` of `Customer.balance` over `Order.amount_total`, where `date_shipped is None and order_status != 'Cancelled'` |
| 3 | `Rule.sum` of `Order.amount_total` over `Item.amount` |
| 4 | `Rule.formula` for `Item.amount = quantity * unit_price` |
| 5 | `Rule.copy` of `Item.unit_price` from `Product.unit_price` |
| not in the requirement | A constraint, `unit_price_from_product`, that blocks changing `Item.unit_price` directly. |

The same folder also has `logic_flow_check_credit.md` and a logic diagram in `logic_diagrams/`.

---

**You** (16:23:34)

Change requirement 4: 10% off for more than 5 of a carbon-neutral product. Then implement it.

---

**AI** (16:25:19)

Requirement 4 now reads: *"The Item amount is the quantity * unit_price, with 10% off for more than 5 of a carbon-neutral product."* It is implemented and checked against a running server. No product is flagged carbon-neutral yet, so no existing order changes.

**Requirement and rules**
- `docs/requirements/check_credit/requirements.md` has the new text, and so does the docstring in `check_credit.py`, which is now v1.1.
- The `Item.amount` formula applies the discount when the item is carbon-neutral and its quantity is over 5. The 5 and the 10% are read from `sys_config`, not hard-coded.
- A new copy rule takes `Item.carbon_neutral` from the Product.
- A new constraint, `carbon_neutral_from_product`, stops a caller from setting that flag on an item to get the discount.

**Schema** (there was no carbon-neutral field before)
- I added `product.carbon_neutral`, `item.carbon_neutral`, `sys_config.carbon_discount_quantity` (5) and `sys_config.carbon_discount_percent` (10).
- I applied them to both `db.sqlite` and `db_seeded.sqlite`, so the walkthrough's reset doesn't bring back the old schema. Then I ran `rebuild-from-database`.

**Verification**
- I temporarily flagged Widget carbon-neutral through the API. 5 Widget gave 450, 6 Widget gave 486, and 6 of a non-carbon-neutral Gadget gave 900. Changing a quantity re-priced the item, and patching the flag directly was refused.
- The 62 existing Behave scenarios all pass.
- I restored the database afterward, with no probe data left in it.
- There is no Behave scenario for the discount yet. I'll write them if you ask for tests.

**Docs:** I regenerated the Check Credit logic diagram and logic flow. I also added a change entry to `ad-libs.md` with 2 review items and 3 notes.

**Decisions for you**
1. **Snapshot or live:** the flag is copied to the item when it is saved, like `unit_price`. Flagging a product carbon-neutral later therefore doesn't re-price existing items. Say if you want the discount to follow the product live instead.
2. **Which products:** none are flagged, because the requirement doesn't say. Tell me which ones are carbon-neutral and I'll set them.
3. **Admin App:** `rebuild-from-database` wrote `ui/admin/admin-merge.yaml` because `admin.yaml` has been edited. The new fields won't show in the Admin App until it is swapped in. Should I back up `admin.yaml` and replace it, or leave it for you to merge by hand?

---

**You** (16:27:41)

snapshot, you choose, replace it

---

**AI** (16:28:17)

The discount is now a snapshot and the Admin App has the new fields.

- **Snapshot:** this is what's built. `Item.carbon_neutral` is copied from the Product when the item is saved, so flagging a product later doesn't re-price existing items.
- **Carbon-neutral products:** I flagged Green and Thingamajig. I left Widget, Gadget, Egyptian Cotton Sheets and Doodad alone because the tests and seed data use them, and flagging them would change their expected amounts. I applied the flags to both `db.sqlite` and `db_seeded.sqlite`. To change them, PATCH `Product.carbon_neutral`.
- **Admin App:** I replaced `ui/admin/admin.yaml` with the merge file. It adds `carbon_neutral` to Product and Item, and the two discount settings to `SysConfig`. The Submit, Cancel, Claim, Release, Approve, Reject and Ship buttons and the "from state"/"to state" labels all came through. A server start with the new file serves it with the new fields.
- **Backups:** the file it replaced is `admin.yaml.bak`. An older backup that was already there is now `admin.yaml.bak.before_20261229`.
- **Tests:** all 62 existing Behave scenarios still pass with the products flagged. I restored the database afterward, so no test data is left in it.
- **Ad-libs:** `ad-libs.md` now records the snapshot choice, the products I picked and the admin swap. The review count is 9.

There is still no Behave scenario for the discount. Do you want me to write some?

---

**You** (16:28:51)

not yet

---

**AI** (16:28:53)

Understood, I haven't added any Behave scenarios for the discount. Just tell me when you want them.
