ALTER TABLE sales.orders DROP CONSTRAINT fk_orders_created_by;
ALTER TABLE sales.orders ALTER COLUMN created_by DROP NOT NULL;
ALTER TABLE sales.orders DROP COLUMN created_by;
