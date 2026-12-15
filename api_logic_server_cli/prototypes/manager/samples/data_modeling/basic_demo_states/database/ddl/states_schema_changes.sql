-- basic_demo_states: schema changes for Order to Cash (states, constants, derived columns)
-- Run once, from the project root:  sqlite3 database/db.sqlite < database/ddl/states_schema_changes.sql
-- then:  genai-logic rebuild-from-database --db_url=sqlite:///database/db.sqlite

PRAGMA foreign_keys=OFF;
BEGIN;

-- Constants (policy, not per-row data)
CREATE TABLE sys_config (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT DEFAULT 'system',
    discount_review_quantity INTEGER DEFAULT 10,         -- Submit: more than this many green units -> Discount Review
    green_discount_percent NUMERIC(7,4) DEFAULT 10       -- Approve Discount: green Items get this percent off
);
INSERT INTO sys_config (id, name, discount_review_quantity, green_discount_percent) VALUES (1, 'system', 10, 10);

-- Order Fulfillment states and transitions (Rule.state)
CREATE TABLE sys_fulfillment_state (name TEXT PRIMARY KEY);
INSERT INTO sys_fulfillment_state VALUES ('Started'), ('Discount Review'), ('Submitted'), ('Shipped'), ('Cancelled');
CREATE TABLE sys_fulfillment_transition (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    from_state TEXT REFERENCES sys_fulfillment_state(name),   -- NULL: the initial state of a new row
    action TEXT,                                              -- NULL: a change made by setting the state directly
    to_state TEXT NOT NULL REFERENCES sys_fulfillment_state(name),
    condition TEXT);                                          -- NULL, or the name of a routing condition
INSERT INTO sys_fulfillment_transition (from_state, action, to_state, condition) VALUES
    (NULL,              NULL,               'Started',         NULL),
    ('Started',         'submit',           'Discount Review', 'green'),
    ('Started',         'submit',           'Submitted',       NULL),
    ('Discount Review', 'approve_discount', 'Submitted',       NULL),
    ('Discount Review', 'reject_discount',  'Submitted',       NULL),
    ('Submitted',       'ship',             'Shipped',         NULL),
    ('Started',         'cancel',           'Cancelled',       NULL),
    ('Discount Review', 'cancel',           'Cancelled',       NULL),
    ('Submitted',       'cancel',           'Cancelled',       NULL);

-- Order Payment states and transitions (Rule.state)
CREATE TABLE sys_payment_state (name TEXT PRIMARY KEY);
INSERT INTO sys_payment_state VALUES ('Unpaid'), ('Invoiced'), ('Paid');
CREATE TABLE sys_payment_transition (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    from_state TEXT REFERENCES sys_payment_state(name),
    action TEXT,
    to_state TEXT NOT NULL REFERENCES sys_payment_state(name),
    condition TEXT);
INSERT INTO sys_payment_transition (from_state, action, to_state, condition) VALUES
    (NULL,       NULL,      'Unpaid',   NULL),
    ('Unpaid',   'invoice', 'Invoiced', NULL),
    ('Invoiced', 'pay',     'Paid',     NULL);

-- Product: which Products are green
ALTER TABLE product ADD COLUMN green BOOLEAN DEFAULT 0;
UPDATE product SET green = 1 WHERE name = 'Green';

-- Order: recreated, to add the state columns as foreign keys (SQLite cannot add an FK to an existing table otherwise)
CREATE TABLE order_new (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        notes VARCHAR,
        customer_id INTEGER NOT NULL,
        CreatedOn DATE,
        date_shipped DATE,
        amount_total DECIMAL,
        fulfillment_status TEXT DEFAULT 'Started' REFERENCES sys_fulfillment_state(name),
        payment_status TEXT DEFAULT 'Unpaid' REFERENCES sys_payment_state(name),
        item_count INTEGER DEFAULT 0,                  -- Rule.count: Submit needs at least one Item
        green_quantity INTEGER DEFAULT 0,              -- Rule.sum: units of green Products (routes Submit)
        date_submitted DATETIME,                       -- set by Submit
        approved_by VARCHAR,                           -- set by Approve Discount
        date_approved DATETIME,                        -- set by Approve Discount
        discount_percent NUMERIC(7,4) DEFAULT 0,       -- set by Approve Discount (green Items)
        FOREIGN KEY(customer_id) REFERENCES customer (id)
);
INSERT INTO order_new (id, notes, customer_id, CreatedOn, date_shipped, amount_total,
                       fulfillment_status, payment_status)
    SELECT id, notes, customer_id, CreatedOn, date_shipped, amount_total,
           CASE WHEN date_shipped IS NOT NULL THEN 'Shipped' ELSE 'Started' END,
           CASE WHEN date_shipped IS NOT NULL THEN 'Paid' ELSE 'Unpaid' END
    FROM "order";
DROP TABLE "order";
ALTER TABLE order_new RENAME TO "order";

-- Item: green (copied from Product) and its discount percent (from the Order, when green)
ALTER TABLE item ADD COLUMN green BOOLEAN DEFAULT 0;
ALTER TABLE item ADD COLUMN discount_percent NUMERIC(7,4) DEFAULT 0;
UPDATE item SET green = (SELECT green FROM product WHERE product.id = item.product_id);

-- Initialize the new derived Order columns for the existing rows
UPDATE "order" SET item_count = (SELECT COUNT(*) FROM item WHERE item.order_id = "order".id),
                   green_quantity = (SELECT COALESCE(SUM(quantity), 0) FROM item WHERE item.order_id = "order".id AND item.green = 1);

COMMIT;
PRAGMA foreign_keys=ON;
PRAGMA foreign_key_check;
