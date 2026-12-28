-- basic_demo_process: schema for Order to Cash (Check Credit, Order Approval, Order Fulfillment)
-- Applied once to database/db.sqlite, then: genai-logic rebuild-from-database --db_url=sqlite:///database/db.sqlite

-- Constants (policy, not data): one row
CREATE TABLE sys_config (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT DEFAULT 'system',
    approval_threshold NUMERIC(15,2) DEFAULT 1000,       -- an Order over this amount needs approval
    approval_respond_days INTEGER DEFAULT 2,             -- sales managers respond within
    escalation_respond_days INTEGER DEFAULT 2,           -- the sales director gets this many more days
    approval_role TEXT DEFAULT 'sales_manager',          -- the team an approval goes to
    escalation_role TEXT DEFAULT 'sales_director',       -- the team an approval is escalated to
    fulfillment_role TEXT DEFAULT 'warehouse'            -- the team an Order ready to ship goes to
);
INSERT INTO sys_config (name) VALUES ('system');

-- Order states (Rule.state on order.order_status)
CREATE TABLE sys_order_status_state (name TEXT PRIMARY KEY);
CREATE TABLE sys_order_status_transition (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    from_state TEXT REFERENCES sys_order_status_state(name),
    action TEXT,
    to_state TEXT NOT NULL REFERENCES sys_order_status_state(name),
    condition TEXT);
INSERT INTO sys_order_status_state (name) VALUES ('Started'), ('Awaiting Approval'), ('Ready to Ship'), ('Shipped'), ('Cancelled');
INSERT INTO sys_order_status_transition (from_state, action, to_state, condition) VALUES
    (NULL,                NULL,      'Started',           NULL),
    ('Started',           'submit',  'Awaiting Approval', 'needs_approval'),
    ('Started',           'submit',  'Ready to Ship',     NULL),
    ('Awaiting Approval', 'approve', 'Ready to Ship',     NULL),
    ('Awaiting Approval', 'reject',  'Cancelled',         NULL),
    ('Ready to Ship',     'ship',    'Shipped',           NULL),
    ('Started',           'cancel',  'Cancelled',         NULL),
    ('Awaiting Approval', 'cancel',  'Cancelled',         NULL),
    ('Ready to Ship',     'cancel',  'Cancelled',         NULL);

ALTER TABLE "order" ADD COLUMN order_status TEXT DEFAULT 'Started' REFERENCES sys_order_status_state(name);
ALTER TABLE "order" ADD COLUMN item_count INTEGER DEFAULT 0;
-- existing rows: shipped orders are Shipped, the rest Started; item_count backfilled (the rule maintains it from now on)
UPDATE "order" SET order_status = CASE WHEN date_shipped IS NULL THEN 'Started' ELSE 'Shipped' END;
UPDATE "order" SET item_count = (SELECT COUNT(*) FROM item WHERE item.order_id = "order".id);

-- Approval task states
CREATE TABLE sys_order_approval_state (name TEXT PRIMARY KEY);
CREATE TABLE sys_order_approval_transition (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    from_state TEXT REFERENCES sys_order_approval_state(name),
    action TEXT,
    to_state TEXT NOT NULL REFERENCES sys_order_approval_state(name),
    condition TEXT);
INSERT INTO sys_order_approval_state (name) VALUES ('Queued'), ('Claimed'), ('Approved'), ('Rejected'), ('Withdrawn');
INSERT INTO sys_order_approval_transition (from_state, action, to_state, condition) VALUES
    (NULL,      NULL,       'Queued',    NULL),
    ('Queued',  'claim',    'Claimed',   NULL),
    ('Claimed', 'release',  'Queued',    NULL),
    ('Claimed', 'approve',  'Approved',  NULL),
    ('Claimed', 'reject',   'Rejected',  NULL),
    ('Queued',  'escalate', 'Queued',    NULL),
    ('Claimed', 'escalate', 'Queued',    NULL),
    ('Queued',  'withdraw', 'Withdrawn', NULL),
    ('Claimed', 'withdraw', 'Withdrawn', NULL);

CREATE TABLE sys_task_order_approval (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL REFERENCES "order"(id),
    task_status TEXT DEFAULT 'Queued' REFERENCES sys_order_approval_state(name),
    assigned_role TEXT,                  -- the team whose queue holds it (sales managers; the director once escalated)
    claimed_by TEXT,
    claimed_on DATETIME,
    respond_by DATETIME,
    escalated_on DATETIME,
    reason TEXT,
    created_by TEXT,
    created_on DATETIME,
    created_amount_total NUMERIC(15,2),  -- snapshot when created
    decided_by TEXT,
    decided_on DATETIME,
    decided_amount_total NUMERIC(15,2),  -- snapshot when decided
    decision_comment TEXT);

-- Fulfillment task states
CREATE TABLE sys_order_fulfillment_state (name TEXT PRIMARY KEY);
CREATE TABLE sys_order_fulfillment_transition (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    from_state TEXT REFERENCES sys_order_fulfillment_state(name),
    action TEXT,
    to_state TEXT NOT NULL REFERENCES sys_order_fulfillment_state(name),
    condition TEXT);
INSERT INTO sys_order_fulfillment_state (name) VALUES ('Queued'), ('Claimed'), ('Shipped'), ('Withdrawn');
INSERT INTO sys_order_fulfillment_transition (from_state, action, to_state, condition) VALUES
    (NULL,      NULL,       'Queued',    NULL),
    ('Queued',  'claim',    'Claimed',   NULL),
    ('Claimed', 'release',  'Queued',    NULL),
    ('Claimed', 'ship',     'Shipped',   NULL),
    ('Queued',  'withdraw', 'Withdrawn', NULL),
    ('Claimed', 'withdraw', 'Withdrawn', NULL);

CREATE TABLE sys_task_order_fulfillment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL REFERENCES "order"(id),
    task_status TEXT DEFAULT 'Queued' REFERENCES sys_order_fulfillment_state(name),
    assigned_role TEXT,
    claimed_by TEXT,
    claimed_on DATETIME,
    reason TEXT,
    created_by TEXT,
    created_on DATETIME,
    decided_by TEXT,
    decided_on DATETIME);

-- App Integration: messages saved with the data, sent after the commit (deferred=True; integration/kafka/outbox.py)
CREATE TABLE sys_outbox (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic TEXT NOT NULL,
    message_key TEXT,
    payload TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Pending',   -- Pending, Sent, or Not Configured (no Kafka when it was saved: never sent)
    created_on DATETIME NOT NULL,
    claimed_on DATETIME,
    sent_on DATETIME,
    attempts INTEGER NOT NULL DEFAULT 0,
    last_error TEXT);
