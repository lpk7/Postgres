-- Add created_by column to sales.orders (nullable initially)
ALTER TABLE sales.orders ADD COLUMN IF NOT EXISTS created_by INTEGER;

-- Add foreign key constraint
ALTER TABLE sales.orders ADD CONSTRAINT fk_orders_created_by 
FOREIGN KEY (created_by) REFERENCES auth.users(id);

-- Set default created_by for existing orders to first user in auth.users
UPDATE sales.orders 
SET created_by = (SELECT id FROM auth.users ORDER BY id LIMIT 1) 
WHERE created_by IS NULL;

-- Make created_by NOT NULL
ALTER TABLE sales.orders ALTER COLUMN created_by SET NOT NULL;
