-- basic_demo_states: schema additions for the Order fulfillment and payment states (run once, then rebuild-from-database)
CREATE TABLE sys_config (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT DEFAULT 'system',
    discount_review_quantity INTEGER DEFAULT 10,       -- Submit: more than this many green units -> Discount Review
    green_discount_percent NUMERIC(7,4) DEFAULT 10     -- Approve Discount: percent off green Items
);
INSERT INTO sys_config (id, name, discount_review_quantity, green_discount_percent) VALUES (1, 'system', 10, 10);

ALTER TABLE product ADD COLUMN green TEXT DEFAULT 'no';               -- 'yes' / 'no'

ALTER TABLE item ADD COLUMN green TEXT;                               -- copied from Product
ALTER TABLE item ADD COLUMN discount_percent NUMERIC(7,4) DEFAULT 0;  -- from the Order's approved green discount

ALTER TABLE "order" ADD COLUMN fulfillment_status TEXT DEFAULT 'Started';  -- Started, Discount Review, Submitted, Shipped, Cancelled
ALTER TABLE "order" ADD COLUMN payment_status TEXT DEFAULT 'Unpaid';       -- Unpaid, Invoiced, Paid
ALTER TABLE "order" ADD COLUMN action TEXT;                                -- the button pressed: Submit, Approve Discount, Reject Discount, Ship, Cancel, Invoice, Pay
ALTER TABLE "order" ADD COLUMN submitted_on DATETIME;
ALTER TABLE "order" ADD COLUMN approved_by TEXT;
ALTER TABLE "order" ADD COLUMN approved_on DATETIME;
ALTER TABLE "order" ADD COLUMN green_discount_percent NUMERIC(7,4) DEFAULT 0;  -- set by Approve Discount
ALTER TABLE "order" ADD COLUMN item_count INTEGER DEFAULT 0;
ALTER TABLE "order" ADD COLUMN green_quantity INTEGER DEFAULT 0;

-- existing rows
UPDATE product SET green = CASE WHEN name = 'Green' THEN 'yes' ELSE 'no' END;
UPDATE item SET green = (SELECT green FROM product WHERE product.id = item.product_id), discount_percent = 0;
UPDATE "order" SET fulfillment_status = CASE WHEN date_shipped IS NOT NULL THEN 'Shipped' ELSE 'Started' END,
                   payment_status     = CASE WHEN date_shipped IS NOT NULL THEN 'Paid' ELSE 'Unpaid' END,
                   green_discount_percent = 0,
                   item_count     = (SELECT COUNT(*) FROM item WHERE item.order_id = "order".id),
                   green_quantity = (SELECT COALESCE(SUM(quantity),0) FROM item WHERE item.order_id = "order".id AND item.green = 'yes');
