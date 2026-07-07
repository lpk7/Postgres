-- Создание схемы sales
CREATE SCHEMA IF NOT EXISTS sales;

-- Таблица заказов
CREATE TABLE IF NOT EXISTS sales.orders (
    id SERIAL PRIMARY KEY,
    status VARCHAR(20) NOT NULL DEFAULT 'unpublished' CHECK (status IN ('unpublished', 'new', 'processing', 'pending', 'packing', 'shipped')),
    total_amount DECIMAL(10, 2) NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    warehouse_id INTEGER NOT NULL REFERENCES catalog.warehouses(id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

-- Таблица позиций заказа
CREATE TABLE IF NOT EXISTS sales.order_items (
    id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES sales.orders(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    product_id INTEGER NOT NULL REFERENCES catalog.products(id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    price DECIMAL(10, 2) NOT NULL
);

-- Индекс для быстрого поиска позиций заказа по order_id
CREATE INDEX IF NOT EXISTS idx_order_items_order_id ON sales.order_items(order_id);

-- Индекс для быстрого поиска заказов по складу
CREATE INDEX IF NOT EXISTS idx_orders_warehouse_id ON sales.orders(warehouse_id);
