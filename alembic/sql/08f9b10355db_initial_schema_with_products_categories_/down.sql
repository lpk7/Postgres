-- Откат схемы catalog
DROP TRIGGER IF EXISTS trigger_check_single_central_warehouse ON catalog.warehouses;
DROP FUNCTION IF EXISTS check_single_central_warehouse();
DROP TABLE IF EXISTS catalog.warehouses;
DROP TABLE IF EXISTS catalog.products;
DROP TABLE IF EXISTS catalog.product_categories;
DROP SCHEMA IF EXISTS catalog;
