-- Создание схемы catalog
CREATE SCHEMA IF NOT EXISTS catalog;

-- Таблица категорий товаров
CREATE TABLE IF NOT EXISTS catalog.product_categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
);

-- Таблица товаров
CREATE TABLE IF NOT EXISTS catalog.products (
    id SERIAL PRIMARY KEY,
    sku VARCHAR(30) NOT NULL UNIQUE,
    name VARCHAR(255) NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    product_category_id INTEGER NOT NULL REFERENCES catalog.product_categories(id)
);

-- Таблица складов
CREATE TABLE IF NOT EXISTS catalog.warehouses (
    id SERIAL PRIMARY KEY,
    city VARCHAR(100) NOT NULL,
    address VARCHAR(255) NOT NULL,
    label VARCHAR(100),
    is_central BOOLEAN NOT NULL DEFAULT FALSE
);

-- Ограничение: только один центральный склад
CREATE OR REPLACE FUNCTION check_single_central_warehouse()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.is_central = TRUE THEN
        -- Если добавляем новый центральный склад
        IF TG_OP = 'INSERT' THEN
            IF EXISTS (SELECT 1 FROM catalog.warehouses WHERE is_central = TRUE AND id != NEW.id) THEN
                RAISE EXCEPTION 'Может быть только один центральный склад';
            END IF;
        -- Если обновляем склад в центральный
        ELSIF TG_OP = 'UPDATE' THEN
            IF NEW.is_central != OLD.is_central AND NEW.is_central = TRUE THEN
                IF EXISTS (SELECT 1 FROM catalog.warehouses WHERE is_central = TRUE AND id != NEW.id) THEN
                    RAISE EXCEPTION 'Может быть только один центральный склад';
                END IF;
            END IF;
        END IF;
    END IF;
    
    -- При удалении не даем удалить единственный центральный склад
    IF TG_OP = 'DELETE' THEN
        IF EXISTS (SELECT 1 FROM catalog.warehouses WHERE is_central = TRUE AND id = OLD.id) THEN
            IF (SELECT COUNT(*) FROM catalog.warehouses WHERE is_central = TRUE) = 1 THEN
                RAISE EXCEPTION 'Нельзя удалить единственный центральный склад';
            END IF;
        END IF;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_check_single_central_warehouse
BEFORE INSERT OR UPDATE OR DELETE ON catalog.warehouses
FOR EACH ROW EXECUTE FUNCTION check_single_central_warehouse();
