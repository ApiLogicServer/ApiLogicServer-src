-- order_entry: schema additions (extraction.md section 6). Additions only; portable SQL.
-- The legacy tables already hold every derived column the rules need (customer.balance, order.amount_total,
-- item.amount, item.unit_price), and build_dev_db.py indexes every foreign key column, so the only addition is sys_config.

-- sys_config: one row. The legacy logic reads no configuration constant and stamps no columns, so it has only the
-- standard columns for now; later processes add theirs.
CREATE TABLE sys_config (
    id INTEGER PRIMARY KEY,
    name VARCHAR(100),
    notes VARCHAR(500)
);
INSERT INTO sys_config (id, name, notes) VALUES (1, 'default', 'demo_eai_modernized settings (one row)');
