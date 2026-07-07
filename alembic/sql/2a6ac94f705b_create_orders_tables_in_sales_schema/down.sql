-- Откат таблиц заказов
DROP INDEX IF EXISTS sales.idx_orders_warehouse_id;
DROP INDEX IF EXISTS sales.idx_order_items_order_id;
DROP TABLE IF EXISTS sales.order_items;
DROP TABLE IF EXISTS sales.orders;
DROP SCHEMA IF EXISTS sales;
