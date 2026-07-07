-- Удаление ограничений ссылочной целостности

ALTER TABLE catalog.products
DROP CONSTRAINT IF EXISTS fk_products_categories;

ALTER TABLE sales.order_items
DROP CONSTRAINT IF EXISTS fk_order_items_orders;

ALTER TABLE sales.order_items
DROP CONSTRAINT IF EXISTS fk_order_items_products;

ALTER TABLE sales.orders
DROP CONSTRAINT IF EXISTS fk_orders_warehouses;
