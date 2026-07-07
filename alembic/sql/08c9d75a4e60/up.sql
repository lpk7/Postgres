-- Добавление ограничений ссылочной целостности для product_categories -> products
ALTER TABLE catalog.products
ADD CONSTRAINT fk_products_categories
FOREIGN KEY (product_category_id)
REFERENCES catalog.product_categories(id)
ON DELETE RESTRICT
ON UPDATE CASCADE;

-- Добавление ограничений ссылочной целостности для orders -> order_items
ALTER TABLE sales.order_items
ADD CONSTRAINT fk_order_items_orders
FOREIGN KEY (order_id)
REFERENCES sales.orders(id)
ON DELETE CASCADE
ON UPDATE CASCADE;

-- Добавление ограничений ссылочной целостности для products -> order_items
ALTER TABLE sales.order_items
ADD CONSTRAINT fk_order_items_products
FOREIGN KEY (product_id)
REFERENCES catalog.products(id)
ON DELETE RESTRICT
ON UPDATE CASCADE;

-- Добавление ограничений ссылочной целостности для warehouses -> orders
ALTER TABLE sales.orders
ADD CONSTRAINT fk_orders_warehouses
FOREIGN KEY (warehouse_id)
REFERENCES catalog.warehouses(id)
ON DELETE RESTRICT
ON UPDATE CASCADE;
